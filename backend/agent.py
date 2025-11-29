"""
LangGraph multi-agent pipeline for Discharge Summary generation.

Requirements:
    pip install langgraph psycopg2-binary pydantic openai

Environment variables:
    PG_HOST, PG_PORT, PG_DB, PG_USER, PG_PASSWORD
    OPENAI_API_KEY (or change llm client as needed)
"""
from __future__ import annotations
from typing import TypedDict, Optional, Dict, Any, List
from datetime import datetime
import os
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from langgraph.graph import StateGraph, END
from openai import OpenAI

# -----------------------------
# DB & LLM HELPERS
# -----------------------------

def get_pg_conn():
    return psycopg2.connect(
        host=os.getenv("PG_HOST", "localhost"),
        port=os.getenv("PG_PORT", "5432"),
        dbname=os.getenv("PG_DB", "hackathon_db"),
        user=os.getenv("PG_USER", "postgres"),
        password=os.getenv("PG_PASSWORD", "Saloni123"),
    )

from dotenv import load_dotenv
load_dotenv()

llm_client = OpenAI()  # uses OPENAI_API_KEY by default


def llm_completion(system_prompt: str, user_prompt: str, model: str = "gpt-4.1-mini") -> str:
    """
    Simple helper that returns text from an OpenAI chat completion.
    Replace model name with what you have.
    """
    resp = llm_client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )
    return resp.choices[0].message.content.strip()


# -----------------------------
# GRAPH STATE
# -----------------------------

class DischargeState(TypedDict, total=False):
    # Input seeds
    encounter_id: int
    discharge_request_id: Optional[int]

    # Raw DB records
    patient: Dict[str, Any]
    encounter: Dict[str, Any]
    discharge_request: Optional[Dict[str, Any]]
    bill: Optional[Dict[str, Any]]
    payments: List[Dict[str, Any]]
    insurance: Optional[Dict[str, Any]]
    discharges_row: Optional[Dict[str, Any]]
    clinical_notes: List[Dict[str, Any]]
    vital_signs: List[Dict[str, Any]]
    procedures: List[Dict[str, Any]]
    lab_results: List[Dict[str, Any]]
    radiology_reports: List[Dict[str, Any]]
    discharge_meds: List[Dict[str, Any]]

    # Derived / narrative fields (sections of template)
    hospital_name: str
    hospital_helpline_number: str
    department_contact: str
    emergency_number: str

    discharge_status: str

    # 2. patient details
    patient_age: Optional[int]

    # 3. treating team
    primary_consultant_name: str
    attending_doctor_name: str
    nursing_incharge_name: str

    # 4. clinical summary
    chief_complaints_text: str
    history_of_present_illness_text: str
    general_examination_text: str
    systemic_examination_text: str
    final_diagnosis_text: str

    # 5. hospital course & events
    hospital_course_text: str
    procedures_summary_table: List[Dict[str, Any]]
    procedures_summary_text: str
    key_labs_table: List[Dict[str, Any]]
    radiology_table: List[Dict[str, Any]]
    vital_last: Dict[str, Any]

    # 6. discharge meds
    discharge_meds_table: List[Dict[str, Any]]

    # 7. advice & follow-up
    general_discharge_advice_text: str
    diet_advice_text: str
    activity_advice_text: str
    red_flag_signs_text: str
    follow_up_plan: List[Dict[str, Any]]

    # 8. billing & insurance overview
    final_patient_payable_amount: float

    # 9. workflow & TAT
    workflow_meta: Dict[str, Any]

    # 10. signatures & acknowledgements
    consultant_name: str
    consultant_sign_datetime: str
    prepared_by_name: str
    prepared_by_role: str
    prepared_by_sign_datetime: str
    patient_or_guardian_name: str
    relationship: str
    ack_datetime: str

    # 11. final JSON & markdown
    summary_json: Dict[str, Any]
    discharge_markdown: str


# -----------------------------
# AGENT 1: CORE ENCOUNTER + PATIENT
# -----------------------------

def fetch_core_data_agent(state: DischargeState) -> DischargeState:
    encounter_id = state["encounter_id"]

    with get_pg_conn() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        # encounters
        cur.execute(
            """
            SELECT *
            FROM encounters
            WHERE encounter_id = %s
            """,
            (encounter_id,),
        )
        encounter = cur.fetchone()
        if not encounter:
            raise ValueError(f"No encounter found for id={encounter_id}")

        # patient
        cur.execute(
            """
            SELECT *
            FROM patients
            WHERE patient_id = %s
            """,
            (encounter["patient_id"],),
        )
        patient = cur.fetchone()
        if not patient:
            raise ValueError(f"No patient found for patient_id={encounter['patient_id']}")

        # optional: discharge_request for this encounter
        cur.execute(
            """
            SELECT *
            FROM discharge_requests
            WHERE encounter_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (encounter_id,),
        )
        discharge_request = cur.fetchone()

        # optional: discharges row
        cur.execute(
            """
            SELECT *
            FROM discharges
            WHERE encounter_id = %s
            ORDER BY discharge_id DESC
            LIMIT 1
            """,
            (encounter_id,),
        )
        discharges_row = cur.fetchone()

    # simple age calc
    patient_age = None
    if patient.get("date_of_birth"):
        dob = patient["date_of_birth"]
        if isinstance(dob, datetime):
            dob = dob.date()
        today = datetime.utcnow().date()
        patient_age = today.year - dob.year - (
            (today.month, today.day) < (dob.month, dob.day)
        )

    # TODO: hospital_name, helpline etc - for hackathon, set config constants or env
    hospital_name = os.getenv("HOSPITAL_NAME", "Hackathon Demo Hospital")
    hospital_helpline_number = os.getenv("HOSPITAL_HELPLINE", "+91-9999999999")
    department_contact = os.getenv("DEPARTMENT_CONTACT", "+91-8888888888")
    emergency_number = os.getenv("EMERGENCY_NUMBER", "108")

    return {
        **state,
        "patient": patient,
        "encounter": encounter,
        "discharge_request": discharge_request,
        "discharges_row": discharges_row,
        "patient_age": patient_age,
        "hospital_name": hospital_name,
        "hospital_helpline_number": hospital_helpline_number,
        "department_contact": department_contact,
        "emergency_number": emergency_number,
        # simple derived status at discharge
        "discharge_status": encounter.get("status", "completed"),
    }


# -----------------------------
# AGENT 2: CLINICAL & RAW DATA FETCHER
# -----------------------------

def fetch_clinical_and_billing_agent(state: DischargeState) -> DischargeState:
    encounter_id = state["encounter_id"]
    with get_pg_conn() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
        # clinical_notes
        cur.execute(
            """
            SELECT *
            FROM clinical_notes
            WHERE encounter_id = %s
            ORDER BY created_at
            """,
            (encounter_id,),
        )
        clinical_notes = cur.fetchall() or []

        # vital_signs
        cur.execute(
            """
            SELECT *
            FROM vital_signs
            WHERE encounter_id = %s
            ORDER BY recorded_at
            """,
            (encounter_id,),
        )
        vital_signs = cur.fetchall() or []

        # procedures
        cur.execute(
            """
            SELECT *
            FROM procedures
            WHERE encounter_id = %s
            ORDER BY procedure_date
            """,
            (encounter_id,),
        )
        procedures = cur.fetchall() or []

        # lab_results
        cur.execute(
            """
            SELECT *
            FROM lab_results
            WHERE encounter_id = %s
            ORDER BY result_datetime
            """,
            (encounter_id,),
        )
        lab_results = cur.fetchall() or []

        # radiology_reports
        cur.execute(
            """
            SELECT *
            FROM radiology_reports
            WHERE encounter_id = %s
            ORDER BY report_datetime
            """,
            (encounter_id,),
        )
        radiology_reports = cur.fetchall() or []

        # medications (discharge meds)
        cur.execute(
            """
            SELECT *
            FROM medications
            WHERE encounter_id = %s
              AND is_discharge_med = TRUE
            ORDER BY start_datetime
            """,
            (encounter_id,),
        )
        discharge_meds = cur.fetchall() or []

        # bills
        cur.execute(
            """
            SELECT *
            FROM bills
            WHERE encounter_id = %s
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (encounter_id,),
        )
        bill = cur.fetchone()

        # payments
        payments = []
        if bill:
            cur.execute(
                """
                SELECT *
                FROM payments
                WHERE bill_id = %s
                ORDER BY paid_at
                """,
                (bill["bill_id"],),
            )
            payments = cur.fetchall() or []

        # insurance_policy
        cur.execute(
            """
            SELECT *
            FROM insurance_policy
            WHERE encounter_id = %s
            ORDER BY submitted_at DESC
            LIMIT 1
            """,
            (encounter_id,),
        )
        insurance = cur.fetchone()

    return {
        **state,
        "clinical_notes": clinical_notes,
        "vital_signs": vital_signs,
        "procedures": procedures,
        "lab_results": lab_results,
        "radiology_reports": radiology_reports,
        "discharge_meds": discharge_meds,
        "bill": bill,
        "payments": payments,
        "insurance": insurance,
    }


# -----------------------------
# AGENT 3: TREATING TEAM (ROLES)
# -----------------------------

def treating_team_agent(state: DischargeState) -> DischargeState:
    encounter = state["encounter"]
    attendant_id = encounter.get("attendant_id")

    primary_consultant_name = "Dr. Primary Consultant"
    attending_doctor_name = "Dr. Attending Resident"
    nursing_incharge_name = "Nurse In-charge"

    if attendant_id:
        with get_pg_conn() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT *
                FROM roles
                WHERE attendant_id::text = %s
                """,
                (str(attendant_id),),
            )
            role_row = cur.fetchone()
            if role_row:
                # naive mapping: if role contains 'Consultant', otherwise 'Resident', etc.
                role_title = (role_row.get("role") or "").lower()
                name = role_row.get("attendant_name") or "Unknown"
                if "consultant" in role_title:
                    primary_consultant_name = name
                elif "resident" in role_title or "doctor" in role_title:
                    attending_doctor_name = name
                elif "nurse" in role_title:
                    nursing_incharge_name = name

    return {
        **state,
        "primary_consultant_name": primary_consultant_name,
        "attending_doctor_name": attending_doctor_name,
        "nursing_incharge_name": nursing_incharge_name,
    }


# -----------------------------
# AGENT 4: CLINICAL SUMMARY (SECTION 4)
# -----------------------------

def clinical_summary_agent(state: DischargeState) -> DischargeState:
    encounter = state["encounter"]
    patient = state["patient"]
    clinical_notes = state.get("clinical_notes", [])
    discharge_request = state.get("discharge_request")

    diagnosis = (
        (discharge_request or {}).get("final_diagnosis_text")
        or encounter.get("diagnosis")
        or ""
    )

    # Combine all clinical notes text
    notes_text = "\n\n".join(
        f"[{row.get('note_type') or ''}] {row.get('note_text') or ''}"
        for row in clinical_notes
    )

    system_prompt = (
        "You are a clinical summarization assistant for hospital discharge summaries. "
        "Given raw clinical notes, diagnosis, vitals, and procedures, you must extract:\n"
        "- Chief complaints at admission (1-3 bullet points)\n"
        "- History of present illness (short paragraph)\n"
        "- General examination findings (short paragraph)\n"
        "- Systemic examination findings (short paragraph)\n"
        "Return JSON with keys: chief_complaints, history, general_exam, systemic_exam."
    )

    user_prompt = json.dumps(
        {
            "patient": {
                "name": patient.get("full_name"),
                "age": state.get("patient_age"),
                "gender": patient.get("gender"),
            },
            "diagnosis": diagnosis,
            "clinical_notes": notes_text,
        },
        ensure_ascii=False,
        indent=2,
    )

    raw = llm_completion(system_prompt, user_prompt)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        # fallback: put everything in history
        parsed = {
            "chief_complaints": "",
            "history": raw,
            "general_exam": "",
            "systemic_exam": "",
        }

    return {
        **state,
        "chief_complaints_text": parsed.get("chief_complaints", ""),
        "history_of_present_illness_text": parsed.get("history", ""),
        "general_examination_text": parsed.get("general_exam", ""),
        "systemic_examination_text": parsed.get("systemic_exam", ""),
        "final_diagnosis_text": diagnosis,
    }


# -----------------------------
# AGENT 5: HOSPITAL COURSE & EVENTS (SECTION 5)
# -----------------------------

def hospital_course_agent(state: DischargeState) -> DischargeState:
    clinical_notes = state.get("clinical_notes", [])
    procedures = state.get("procedures", [])
    lab_results = state.get("lab_results", [])
    radiology_reports = state.get("radiology_reports", [])
    vital_signs = state.get("vital_signs", [])

    # Build simple tables for procedures, labs, radiology
    procedures_table = []
    for p in procedures:
        procedures_table.append(
            {
                "date": p.get("procedure_date"),
                "procedure_name": p.get("procedure_name"),
                "anesthesia_type": p.get("anesthesia_type"),
                "findings": p.get("findings"),
                "duration_hrs": p.get("duration_hrs"),
            }
        )

    labs_table = []
    for lab in lab_results:
        labs_table.append(
            {
                "test_name": lab.get("test_name"),
                "result_value": lab.get("result_value"),
                "unit": lab.get("unit"),
                "is_abnormal": "Y" if lab.get("is_abnormal") else "N",
                "result_datetime": lab.get("result_datetime"),
            }
        )

    radiology_table = []
    for r in radiology_reports:
        radiology_table.append(
            {
                "report_datetime": r.get("report_datetime"),
                "modality": r.get("modality"),
                "report_text_short": (r.get("report_text") or "")[:200],
            }
        )

    # Last vital signs
    vital_last = {}
    if vital_signs:
        last = sorted(vital_signs, key=lambda v: v["recorded_at"] or datetime.min)[-1]
        vital_last = {
            "temp_c": last.get("temp_c"),
            "bp_systolic": last.get("bp_systolic"),
            "bp_diastolic": last.get("bp_diastolic"),
            "heart_rate": last.get("heart_rate"),
            "respiratory_rate": last.get("respiratory_rate"),
            "spo2": last.get("spo2"),
        }

    # Hospital course narrative from clinical notes + key events
    system_prompt = (
        "You are drafting the 'Hospital Course' section of a discharge summary. "
        "Given chronological clinical notes, procedures, key labs, and radiology summaries, "
        "write a concise narrative (2-4 short paragraphs) describing the hospital stay "
        "in simple, patient-friendly language but medically accurate."
    )

    user_prompt = json.dumps(
        {
            "clinical_notes": clinical_notes,
            "procedures": procedures_table,
            "key_labs": labs_table[:10],
            "radiology": radiology_table[:5],
        },
        default=str,
        ensure_ascii=False,
        indent=2,
    )

    hospital_course_text = llm_completion(system_prompt, user_prompt)

    # Optional: procedures_summary_text for discharge_requests
    system_prompt_proc = (
        "Summarize the list of procedures into 2-3 sentences, suitable for the "
        "'Procedures performed' paragraph of a discharge summary."
    )
    procedures_summary_text = llm_completion(
        system_prompt_proc, json.dumps(procedures_table, default=str)
    )

    return {
        **state,
        "hospital_course_text": hospital_course_text,
        "procedures_summary_table": procedures_table,
        "procedures_summary_text": procedures_summary_text,
        "key_labs_table": labs_table,
        "radiology_table": radiology_table,
        "vital_last": vital_last,
    }


# -----------------------------
# AGENT 6: DISCHARGE MEDICATIONS (SECTION 6)
# -----------------------------

def discharge_meds_agent(state: DischargeState) -> DischargeState:
    discharge_meds = state.get("discharge_meds", [])
    meds_table = []
    for idx, m in enumerate(discharge_meds, start=1):
        end_dt = m.get("end_datetime")
        meds_table.append(
            {
                "sr": idx,
                "medicine_name": m.get("medicine_name"),
                "dose": m.get("dose"),
                "route": m.get("route"),
                "frequency": m.get("frequency"),
                "end_datetime_or_duration": end_dt,
                "discharge_med_instructions": m.get("discharge_med_instructions"),
            }
        )

    # Narrative for discharge_meds_text in discharge_requests
    system_prompt = (
        "Summarize the discharge medications into a short paragraph that a patient can understand."
    )
    user_prompt = json.dumps(meds_table, default=str)
    discharge_meds_text = llm_completion(system_prompt, user_prompt)

    return {
        **state,
        "discharge_meds_table": meds_table,
        # also push into state so we can later update discharge_requests if needed
        "discharge_meds_text": discharge_meds_text,
    }


# -----------------------------
# AGENT 7: DISCHARGE ADVICE & FOLLOW-UP (SECTION 7)
# -----------------------------

def advice_followup_agent(state: DischargeState) -> DischargeState:
    diagnosis = state.get("final_diagnosis_text", "")
    meds_table = state.get("discharge_meds_table", [])
    patient = state["patient"]

    system_prompt = (
        "You write patient-facing discharge advice for a hospital discharge summary in India. "
        "Keep language simple but medically correct. Return JSON with keys:\n"
        "- general_advice (paragraph)\n"
        "- diet_advice (paragraph)\n"
        "- activity_advice (paragraph)\n"
        "- red_flags (bullet list as single string)\n"
        "- follow_up (list of up to 2 objects with keys: doctor_name, location, datetime, remarks)"
    )

    user_prompt = json.dumps(
        {
            "patient": {
                "name": patient.get("full_name"),
                "age": state.get("patient_age"),
                "gender": patient.get("gender"),
            },
            "diagnosis": diagnosis,
            "medications": meds_table,
        },
        default=str,
        ensure_ascii=False,
        indent=2,
    )

    raw = llm_completion(system_prompt, user_prompt)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = {
            "general_advice": raw,
            "diet_advice": "",
            "activity_advice": "",
            "red_flags": "",
            "follow_up": [],
        }

    return {
        **state,
        "general_discharge_advice_text": parsed.get("general_advice", ""),
        "diet_advice_text": parsed.get("diet_advice", ""),
        "activity_advice_text": parsed.get("activity_advice", ""),
        "red_flag_signs_text": parsed.get("red_flags", ""),
        "follow_up_plan": parsed.get("follow_up", []),
    }


# -----------------------------
# AGENT 8: BILLING & INSURANCE (SECTION 8)
# -----------------------------

def billing_insurance_agent(state: DischargeState) -> DischargeState:
    bill = state.get("bill")
    insurance = state.get("insurance")
    payments = state.get("payments", [])
    discharge_request = state.get("discharge_request")

    gross = bill.get("gross_amount_inr") if bill else 0.0
    net = bill.get("net_amount_inr") if bill else 0.0

    approved = insurance.get("approved_amount_inr") if insurance else 0.0
    patient_payable = float(net or 0.0) - float(approved or 0.0)

    # If insurance is None or claim rejected, patient pays net
    if not insurance or insurance.get("status") in ("rejected", None):
        patient_payable = float(net or 0.0)

    payment_method = (
        (discharge_request or {}).get("payment_method")
        or (bill.get("payment_method") if bill else "Cash")
    )
    tpa_name = (discharge_request or {}).get("tpa_name") or (bill.get("tpa_name") if bill else None)

    return {
        **state,
        "final_patient_payable_amount": patient_payable,
        "billing_insurance": {
            "payment_method": payment_method,
            "tpa_name": tpa_name,
            "bill_number": bill.get("bill_number") if bill else None,
            "gross_amount_inr": gross,
            "discounts_inr": bill.get("discounts_inr") if bill else 0.0,
            "net_amount_inr": net,
            "insurance_claim_number": insurance.get("claim_number") if insurance else None,
            "claim_status": insurance.get("status") if insurance else None,
            "approved_amount_inr": approved,
            "patient_payable_amount": patient_payable,
            "payments": payments,
            "bill_status": bill.get("status") if bill else None,
        },
    }


# -----------------------------
# AGENT 9: WORKFLOW META / TAT (SECTION 9)
# -----------------------------

def workflow_tat_agent(state: DischargeState) -> DischargeState:
    discharge_request = state.get("discharge_request") or {}
    discharges_row = state.get("discharges_row") or {}

    workflow_meta = {
        "discharge_request_id": discharge_request.get("id"),
        "documentation_minutes": discharge_request.get("documentation_minutes"),
        "tpa_clearance_minutes": discharge_request.get("tpa_clearance_minutes"),
        "total_tat_minutes": discharge_request.get("total_tat_minutes"),
        "expected_ready_datetime": discharge_request.get("expected_ready_datetime"),
        "reminder_datetime": discharge_request.get("reminder_datetime"),
        "discharge_ordered_by": discharges_row.get("discharge_ordered_by"),
        "discharge_processed_by": discharges_row.get("discharge_processed_by"),
        "discharge_notes": discharges_row.get("discharge_notes")
        or discharges_row.get("dicharge_notes"),
    }

    return {**state, "workflow_meta": workflow_meta}


# -----------------------------
# AGENT 10: SIGNATURES & ACKS (SECTION 10)
# -----------------------------

def signatures_agent(state: DischargeState) -> DischargeState:
    patient = state["patient"]
    primary_consultant = state.get("primary_consultant_name", "Consultant")
    now_iso = datetime.utcnow().isoformat()

    return {
        **state,
        "consultant_name": primary_consultant,
        "consultant_sign_datetime": now_iso,
        "prepared_by_name": os.getenv("DISCHARGE_PREPARED_BY_NAME", "Discharge Officer"),
        "prepared_by_role": os.getenv("DISCHARGE_PREPARED_BY_ROLE", "Resident Doctor"),
        "prepared_by_sign_datetime": now_iso,
        "patient_or_guardian_name": patient.get("full_name"),
        "relationship": "Self",
        "ack_datetime": now_iso,
    }


# -----------------------------
# AGENT 11: ASSEMBLE JSON + MARKDOWN & SAVE
# -----------------------------

DISCHARGE_TEMPLATE = """## HOSPITAL DISCHARGE SUMMARY

### 1. Hospital & Administrative Details

* **Hospital Name:** {hospital_name}

* **Hospital ID:** {hospital_id}

* **Department / Unit:** {department}
* **Ward:** {ward}
* **Bed No.:** {bed_no}
* **Encounter Number:** {encounter_number}
* **Admission Date & Time:** {admission_datetime}
* **Discharge Order Date & Time:** {discharge_order_datetime}
* **Actual Discharge Date & Time:** {discharge_datetime}
* **Admission Type:** {admission_type}
* **Status at Discharge:** {discharge_status}

---

### 2. Patient Details

* **Patient Name:** {patient_name}
* **UHID / MRN (Patient ID):** {patient_id}
* **Date of Birth / Age:** {dob} (Age: {age})
* **Gender:** {gender}
* **Phone Number:** {phone}
* **Address:** {address}
* **Has Insurance:** {has_insurance}
* **Insurance Policy Provider:** {insurance_provider}
* **Insurance Policy ID:** {insurance_policy_id}

---

### 3. Treating Team

* **Primary Consultant:** {primary_consultant_name}
* **Attending Doctor / Resident:** {attending_doctor_name}
* **Nursing In-charge (Ward):** {nursing_incharge_name}

---

### 4. Clinical Summary

#### 4.1 Chief Complaints at Admission

{chief_complaints_text}

#### 4.2 Relevant History

{history_of_present_illness_text}

#### 4.3 Examination Findings (on Admission)

* **General Examination:** {general_examination_text}
* **Systemic Examination:** {systemic_examination_text}

#### 4.4 Final Diagnosis

> **Final Diagnosis:** {final_diagnosis_text}

---

### 5. Hospital Course & Important Events

#### 5.1 Hospital Course (Day-wise / Phase-wise)

{hospital_course_text}

#### 5.2 Procedures / Surgeries Performed

| Date        | Procedure Name        | Anesthesia Type        | Findings / Notes | Duration (hrs)      |
| ----------- | --------------------- | ---------------------- | ---------------- | ------------------- |
{procedures_rows}

#### 5.3 Key Lab Results During Stay

| Test Name          | Result                | Unit          | Abnormal (Y/N)       | Date & Time              |
| ------------------ | --------------------- | ------------- | -------------------- | ------------------------ |
{lab_rows}

#### 5.4 Radiology / Imaging

| Date & Time            | Modality        | Summary of Report        |
| ---------------------- | --------------- | ------------------------ |
{radiology_rows}

#### 5.5 Vital Signs (Trend / Last Recorded)

* **Last Recorded:**

  * Temp: {temp_c} °C
  * BP: {bp_sys} / {bp_dia} mmHg
  * Heart Rate: {hr} /min
  * Respiratory Rate: {rr} /min
  * SpO₂: {spo2} %

---

### 6. Discharge Medications

| Sr. | Medicine Name        | Dose        | Route        | Frequency        | Duration / Stop Date            | Instructions (Patient-friendly)   |
| --- | -------------------- | ----------- | ------------ | ---------------- | ------------------------------- | --------------------------------- |
{med_rows}

---

### 7. Discharge Advice & Follow-Up Plan

#### 7.1 General Advice

{general_discharge_advice_text}

#### 7.2 Diet Advice

{diet_advice_text}

#### 7.3 Activity / Physiotherapy Advice

{activity_advice_text}

#### 7.4 Warning Signs – When to Return to Hospital / ER

{red_flag_signs_text}

#### 7.5 Follow-Up Visits

| Follow-Up With     | Location / OPD  | Date & Time     | Remarks        |
| ------------------ | --------------- | --------------- | -------------- |
{follow_up_rows}

---

### 8. Billing & Insurance (TPA) Overview

* **Payment Method:** {payment_method}
* **TPA Name (if applicable):** {tpa_name}
* **Bill Number:** {bill_number}
* **Gross Amount (INR):** {gross_amount}
* **Discounts (INR):** {discounts}
* **Net Amount (INR):** {net_amount}
* **Insurance Claim Number:** {claim_number}
* **Claim Status:** {claim_status}
* **Approved Amount (INR):** {approved_amount}
* **Patient Payable (INR):** {patient_payable}
* **Payment Status:** {bill_status}
* **Payment Details:**
{payment_details}

---

### 9. Discharge Workflow & TAT (For Audit / Internal Use – Optional Block)

* **Discharge Request ID:** {discharge_request_id}
* **Documentation Time (Predicted) (min):** {documentation_minutes}
* **TPA Clearance Time (Predicted) (min):** {tpa_clearance_minutes}
* **Total Turnaround Time (Predicted) (min):** {total_tat_minutes}
* **Expected Ready Time (System):** {expected_ready_datetime}
* **Reminder Time (System):** {reminder_datetime}
* **Discharge Ordered By:** {discharge_ordered_by}
* **Discharge Processed By:** {discharge_processed_by}
* **Internal Notes (not printed on patient copy, optional):** {discharge_notes}

---

### 10. Acknowledgements & Signatures

#### 10.1 Consultant / Treating Doctor

I hereby confirm that I have reviewed the above discharge summary and advised the patient/relative regarding the treatment given, medications and follow-up plan.

* **Name:** {consultant_name}
* **Signature:** __________________________
* **Date & Time:** {consultant_sign_datetime}

#### 10.2 Discharge Prepared By

* **Name:** {prepared_by_name}
* **Role:** {prepared_by_role}
* **Signature:** __________________________
* **Date & Time:** {prepared_by_sign_datetime}

#### 10.3 Patient / Parent / Guardian Acknowledgement

I have understood the discharge summary, medications, and follow-up advice explained to me. I have received a copy of this summary.

* **Name:** {patient_or_guardian_name}
* **Relationship to Patient (if not patient):** {relationship}
* **Signature / Thumb Impression:** __________________________
* **Date & Time:** {ack_datetime}

---

### 11. Contact Information

For any post-discharge queries or emergencies, please contact:

* **Hospital Helpline:** {hospital_helpline_number}
* **Department OPD Contact:** {department_contact}
* **Emergency / Casualty:** {emergency_number}
"""


def assemble_and_save_agent(state: DischargeState) -> DischargeState:
    patient = state["patient"]
    encounter = state["encounter"]
    insurance = state.get("insurance") or {}
    billing_insurance = state.get("billing_insurance") or {}
    workflow = state.get("workflow_meta") or {}
    vital_last = state.get("vital_last") or {}

    # Build markdown tables
    procedures_rows = "\n".join(
        f"| {p.get('date')} | {p.get('procedure_name')} | {p.get('anesthesia_type')} | "
        f"{p.get('findings')} | {p.get('duration_hrs')} |"
        for p in state.get("procedures_summary_table", [])
    )

    lab_rows = "\n".join(
        f"| {l.get('test_name')} | {l.get('result_value')} | {l.get('unit')} | "
        f"{l.get('is_abnormal')} | {l.get('result_datetime')} |"
        for l in state.get("key_labs_table", [])
    )

    radiology_rows = "\n".join(
        f"| {r.get('report_datetime')} | {r.get('modality')} | {r.get('report_text_short')} |"
        for r in state.get("radiology_table", [])
    )

    med_rows = "\n".join(
        f"| {m.get('sr')} | {m.get('medicine_name')} | {m.get('dose')} | {m.get('route')} | "
        f"{m.get('frequency')} | {m.get('end_datetime_or_duration')} | "
        f"{m.get('discharge_med_instructions')} |"
        for m in state.get("discharge_meds_table", [])
    )

    follow_up_rows = "\n".join(
        f"| {f.get('doctor_name')} | {f.get('location')} | {f.get('datetime')} | {f.get('remarks')} |"
        for f in state.get("follow_up_plan", [])
    )

    payment_details = ""
    for pay in billing_insurance.get("payments", []):
        payment_details += (
            f"  * {pay.get('payment_type')} – Amount: {pay.get('amount_inr')} – "
            f"Status: {pay.get('status')} – Date: {pay.get('paid_at')}\n"
        )
    if not payment_details:
        payment_details = "  * No payments recorded\n"

    markdown = DISCHARGE_TEMPLATE.format(
        # 1. Hospital & admin
        hospital_name=state.get("hospital_name"),
        hospital_id=patient.get("hospital_id"),
        department=encounter.get("department"),
        ward=encounter.get("ward"),
        bed_no=encounter.get("bed_no"),
        encounter_number=encounter.get("encounter_number"),
        admission_datetime=encounter.get("admission_datetime"),
        discharge_order_datetime=encounter.get("discharge_order_datetime"),
        discharge_datetime=encounter.get("discharge_datetime"),
        admission_type=encounter.get("admission_type"),
        discharge_status=state.get("discharge_status"),

        # 2. patient
        patient_name=patient.get("full_name"),
        patient_id=patient.get("patient_id"),
        dob=patient.get("date_of_birth"),
        age=state.get("patient_age"),
        gender=patient.get("gender"),
        phone=patient.get("phone_number"),
        address=patient.get("address_text"),
        has_insurance=patient.get("has_insurance"),
        insurance_provider=patient.get("insurance_policy_provider"),
        insurance_policy_id=patient.get("insurance_policy_id"),

        # 3. treating team
        primary_consultant_name=state.get("primary_consultant_name"),
        attending_doctor_name=state.get("attending_doctor_name"),
        nursing_incharge_name=state.get("nursing_incharge_name"),

        # 4. clinical
        chief_complaints_text=state.get("chief_complaints_text"),
        history_of_present_illness_text=state.get("history_of_present_illness_text"),
        general_examination_text=state.get("general_examination_text"),
        systemic_examination_text=state.get("systemic_examination_text"),
        final_diagnosis_text=state.get("final_diagnosis_text"),

        # 5. course/events
        hospital_course_text=state.get("hospital_course_text"),
        procedures_rows=procedures_rows or "| - | - | - | - | - |",
        lab_rows=lab_rows or "| - | - | - | - | - |",
        radiology_rows=radiology_rows or "| - | - | - |",
        temp_c=vital_last.get("temp_c", ""),
        bp_sys=vital_last.get("bp_systolic", ""),
        bp_dia=vital_last.get("bp_diastolic", ""),
        hr=vital_last.get("heart_rate", ""),
        rr=vital_last.get("respiratory_rate", ""),
        spo2=vital_last.get("spo2", ""),

        # 6. meds
        med_rows=med_rows or "| - | - | - | - | - | - | - |",

        # 7. advice/follow-up
        general_discharge_advice_text=state.get("general_discharge_advice_text"),
        diet_advice_text=state.get("diet_advice_text"),
        activity_advice_text=state.get("activity_advice_text"),
        red_flag_signs_text=state.get("red_flag_signs_text"),
        follow_up_rows=follow_up_rows or "| - | - | - | - |",

        # 8. billing
        payment_method=billing_insurance.get("payment_method"),
        tpa_name=billing_insurance.get("tpa_name"),
        bill_number=billing_insurance.get("bill_number"),
        gross_amount=billing_insurance.get("gross_amount_inr"),
        discounts=billing_insurance.get("discounts_inr"),
        net_amount=billing_insurance.get("net_amount_inr"),
        claim_number=insurance.get("claim_number"),
        claim_status=insurance.get("status"),
        approved_amount=insurance.get("approved_amount_inr"),
        patient_payable=state.get("final_patient_payable_amount"),
        bill_status=billing_insurance.get("bill_status"),
        payment_details=payment_details,

        # 9. workflow
        discharge_request_id=workflow.get("discharge_request_id"),
        documentation_minutes=workflow.get("documentation_minutes"),
        tpa_clearance_minutes=workflow.get("tpa_clearance_minutes"),
        total_tat_minutes=workflow.get("total_tat_minutes"),
        expected_ready_datetime=workflow.get("expected_ready_datetime"),
        reminder_datetime=workflow.get("reminder_datetime"),
        discharge_ordered_by=workflow.get("discharge_ordered_by"),
        discharge_processed_by=workflow.get("discharge_processed_by"),
        discharge_notes=workflow.get("discharge_notes"),

        # 10. signatures
        consultant_name=state.get("consultant_name"),
        consultant_sign_datetime=state.get("consultant_sign_datetime"),
        prepared_by_name=state.get("prepared_by_name"),
        prepared_by_role=state.get("prepared_by_role"),
        prepared_by_sign_datetime=state.get("prepared_by_sign_datetime"),
        patient_or_guardian_name=state.get("patient_or_guardian_name"),
        relationship=state.get("relationship"),
        ack_datetime=state.get("ack_datetime"),

        # 11. contacts
        hospital_helpline_number=state.get("hospital_helpline_number"),
        department_contact=state.get("department_contact"),
        emergency_number=state.get("emergency_number"),
    )

    # Build summary_json 1:1 with your outline
    summary_json = {
        "patient_details": {
            "patient": patient,
            "patient_age": state.get("patient_age"),
        },
        "encounter_details": encounter,
        "treating_team": {
            "primary_consultant_name": state.get("primary_consultant_name"),
            "attending_doctor_name": state.get("attending_doctor_name"),
            "nursing_incharge_name": state.get("nursing_incharge_name"),
        },
        "clinical_summary": {
            "chief_complaints": state.get("chief_complaints_text"),
            "history": state.get("history_of_present_illness_text"),
            "examination": {
                "general": state.get("general_examination_text"),
                "systemic": state.get("systemic_examination_text"),
            },
            "final_diagnosis_text": state.get("final_diagnosis_text"),
        },
        "hospital_course": state.get("hospital_course_text"),
        "procedures": state.get("procedures_summary_table", []),
        "key_labs": state.get("key_labs_table", []),
        "radiology": state.get("radiology_table", []),
        "vital_signs_last": state.get("vital_last", {}),
        "discharge_medications": state.get("discharge_meds_table", []),
        "discharge_advice": {
            "general": state.get("general_discharge_advice_text"),
            "diet": state.get("diet_advice_text"),
            "activity": state.get("activity_advice_text"),
            "red_flags": state.get("red_flag_signs_text"),
        },
        "follow_up": state.get("follow_up_plan", []),
        "billing_insurance": state.get("billing_insurance", {}),
        "workflow_meta": state.get("workflow_meta", {}),
        "signatures": {
            "consultant_name": state.get("consultant_name"),
            "consultant_sign_datetime": state.get("consultant_sign_datetime"),
            "prepared_by_name": state.get("prepared_by_name"),
            "prepared_by_role": state.get("prepared_by_role"),
            "prepared_by_sign_datetime": state.get("prepared_by_sign_datetime"),
            "patient_or_guardian_name": state.get("patient_or_guardian_name"),
            "relationship": state.get("relationship"),
            "ack_datetime": state.get("ack_datetime"),
        },
        "contact_info": {
            "hospital_helpline_number": state.get("hospital_helpline_number"),
            "department_contact": state.get("department_contact"),
            "emergency_number": state.get("emergency_number"),
        },
    }

    # Save to discharge_summaries table
    discharge_request = state.get("discharge_request")
    discharge_request_id = discharge_request.get("id") if discharge_request else None

    with get_pg_conn() as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO discharge_summaries (discharge_request_id, summary_json)
            VALUES (%s, %s)
            RETURNING id
            """,
            (discharge_request_id, json.dumps(summary_json, default=str)),
        )
        new_id = cur.fetchone()[0]
        conn.commit()
        print(f"Saved discharge_summaries.id={new_id}")

    return {
        **state,
        "summary_json": summary_json,
        "discharge_markdown": markdown,
    }


# -----------------------------
# GRAPH BUILDER
# -----------------------------

def build_discharge_graph():
    graph = StateGraph(DischargeState)

    graph.add_node("fetch_core_data", fetch_core_data_agent)
    graph.add_node("fetch_clinical_and_billing", fetch_clinical_and_billing_agent)
    graph.add_node("treating_team", treating_team_agent)
    graph.add_node("clinical_summary", clinical_summary_agent)
    graph.add_node("hospital_course", hospital_course_agent)
    graph.add_node("discharge_meds", discharge_meds_agent)
    graph.add_node("advice_followup", advice_followup_agent)
    graph.add_node("billing_insurance", billing_insurance_agent)
    graph.add_node("workflow_tat", workflow_tat_agent)
    graph.add_node("signatures", signatures_agent)
    graph.add_node("assemble_and_save", assemble_and_save_agent)

    # Entry
    graph.set_entry_point("fetch_core_data")

    # Edges
    graph.add_edge("fetch_core_data", "fetch_clinical_and_billing")
    graph.add_edge("fetch_clinical_and_billing", "treating_team")
    graph.add_edge("treating_team", "clinical_summary")
    graph.add_edge("clinical_summary", "hospital_course")
    graph.add_edge("hospital_course", "discharge_meds")
    graph.add_edge("discharge_meds", "advice_followup")
    graph.add_edge("advice_followup", "billing_insurance")
    graph.add_edge("billing_insurance", "workflow_tat")
    graph.add_edge("workflow_tat", "signatures")
    graph.add_edge("signatures", "assemble_and_save")
    graph.add_edge("assemble_and_save", END)

    return graph.compile()


# -----------------------------
# USAGE EXAMPLE (for hackathon demo)
# -----------------------------

if __name__ == "__main__":
    app = build_discharge_graph()
    # For demo, hardcode encounter id
    result = app.invoke({"encounter_id": 1})
    print(result["discharge_markdown"])
