import random
from datetime import datetime, timedelta, timezone
import psycopg2
from faker import Faker

# ================== DB CONFIG ==================

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "hackathon_db",
    "user": "postgres",
    "password": "Saloni@123",
}

# ================== DATA VOLUME ==================

NUM_ROLES = 60              # more staff
NUM_PATIENTS = 300          # 10x from 30
MAX_ENCOUNTERS_PER_PATIENT = 4  # some frequent flyers

MIN_NOTES_PER_ENCOUNTER = 1
MAX_NOTES_PER_ENCOUNTER = 8

MIN_VITALS_PER_ENCOUNTER = 2
MAX_VITALS_PER_ENCOUNTER = 15

MIN_MEDS_PER_ENCOUNTER = 2
MAX_MEDS_PER_ENCOUNTER = 12

MIN_LABS_PER_ENCOUNTER = 2
MAX_LABS_PER_ENCOUNTER = 15

MIN_PROCS_PER_ENCOUNTER = 0
MAX_PROCS_PER_ENCOUNTER = 3


fake = Faker("en_IN")

# ================== HELPERS ==================

def weighted_choice(items, weights):
    return random.choices(items, weights=weights, k=1)[0]

def random_gender():
    return weighted_choice(["M", "F", "O"], [0.48, 0.48, 0.04])

def random_department():
    # OPD/wards usually skewed
    return weighted_choice(
        [
            "General Medicine",
            "Cardiology",
            "Orthopedics",
            "Neurology",
            "ICU",
            "Surgery",
            "Nephrology",
            "Oncology",
        ],
        [0.22, 0.15, 0.13, 0.08, 0.1, 0.14, 0.1, 0.08],
    )

def random_ward():
    return weighted_choice(
        ["Ward 1A", "Ward 1B", "Ward 1C", "ICU", "Private", "Semi-Private"],
        [0.2, 0.2, 0.2, 0.1, 0.15, 0.15],
    )

def random_admission_type():
    return weighted_choice(
        ["Emergency", "Elective", "Transfer"],
        [0.55, 0.35, 0.10],
    )

def random_surgery_type():
    return weighted_choice(
        [
            "Laparoscopic Appendectomy",
            "ORIF Hip",
            "CABG",
            "Craniotomy",
            "Cholecystectomy",
            "TURP",
            "AV Fistula Creation",
        ],
        [0.18, 0.12, 0.16, 0.1, 0.18, 0.1, 0.16],
    )

def random_diagnosis():
    return weighted_choice(
        [
            "Acute Appendicitis",
            "Acute Coronary Syndrome",
            "Hip Fracture",
            "Community Acquired Pneumonia",
            "CKD Stage 4",
            "Uncontrolled Diabetes Mellitus",
            "Ischemic Stroke",
            "Acute Exacerbation of COPD",
            "Decompensated Heart Failure",
        ],
        [0.12, 0.13, 0.1, 0.14, 0.12, 0.1, 0.1, 0.1, 0.09],
    )

def random_med_name():
    return weighted_choice(
        [
            "Paracetamol 650mg",
            "Ceftriaxone 1g",
            "Pantoprazole 40mg",
            "Atorvastatin 20mg",
            "Insulin Regular",
            "Furosemide 40mg",
            "Aspirin 75mg",
            "Clopidogrel 75mg",
            "Tazobactam + Piperacillin",
        ],
        [0.2, 0.12, 0.14, 0.08, 0.1, 0.09, 0.12, 0.1, 0.05],
    )

def random_lab_test():
    return weighted_choice(
        [
            ("Hemoglobin", "g/dL", (8, 16)),
            ("Total Leucocyte Count", "/µL", (4000, 20000)),
            ("Platelet Count", "/µL", (100000, 600000)),
            ("Serum Creatinine", "mg/dL", (0.6, 6.0)),
            ("Blood Urea", "mg/dL", (10, 200)),
            ("Random Blood Sugar", "mg/dL", (80, 400)),
            ("Sodium", "mEq/L", (120, 160)),
            ("Potassium", "mEq/L", (2.5, 7.0)),
            ("eGFR", "mL/min/1.73m2", (5, 120)),
        ],
        [0.12, 0.12, 0.12, 0.14, 0.1, 0.16, 0.1, 0.08, 0.06],
    )

def random_tpa_name():
    return weighted_choice(
        [
            "Star Health",
            "MediAssist",
            "Aditya Birla Health",
            "HDFC ERGO",
            "ICICI Lombard",
            "Care Health",
            "Max Bupa",
        ],
        [0.2, 0.18, 0.15, 0.12, 0.12, 0.13, 0.1],
    )

def random_payment_status():
    return weighted_choice(["initiated", "success", "failed"], [0.1, 0.8, 0.1])

def random_insurance_status():
    return weighted_choice(
        ["submitted", "approved", "rejected", "queried"],
        [0.1, 0.6, 0.1, 0.2],
    )

def random_spo2():
    # mildly skew to normal
    return round(random.uniform(90, 99.5), 1)

def random_temp():
    # majority afebrile, some febrile
    if random.random() < 0.7:
        return round(random.uniform(97.0, 99.0), 1)
    return round(random.uniform(99.1, 103.0), 1)


def predict_tpa_clearance_minutes(tpa_name, bill_amount):
    """Rough TPA clearance prediction"""
    base = 160
    variance = 40

    if tpa_name and tpa_name.lower().startswith("star"):
        base = 150
    if bill_amount > 150000:
        base += 20
    if bill_amount > 250000:
        base += 30

    noise = (random.random() - 0.5) * variance
    minutes = max(60, int(base + noise))
    return minutes

# ================== SEED FUNCTION ==================

def seed_data():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    cur = conn.cursor()

    try:
        print("Seeding ROLES...")
        roles = []

        role_types = [
            "Consultant",
            "Junior Resident",
            "Senior Resident",
            "Nurse",
            "Discharge Coordinator",
            "ICU Registrar",
        ]

        for _ in range(NUM_ROLES):
            dept = random_department()
            role_name = random.choice(role_types)
            cur.execute(
                """
                INSERT INTO roles (attendant_name, role, department, gender)
                VALUES (%s, %s, %s, %s)
                RETURNING attendant_id, department, role
                """,
                (fake.name(), role_name, dept, random_gender()),
            )
            roles.append(cur.fetchone())

        def pick_attendant_for_department(dept):
            same_dept = [r for r in roles if r[1] == dept]
            if same_dept:
                return random.choice(same_dept)[0]
            return random.choice(roles)[0]

        print("Seeding PATIENTS...")
        patients = []
        for i in range(NUM_PATIENTS):
            has_ins = random.random() < 0.6
            pid_str = f"UHID{10000 + i}"  # your error example: UHID10470
            dob = fake.date_between(start_date="-90y", end_date="-1y")
            created_at = fake.date_time_between(
                start_date="-120d", end_date="-1d", tzinfo=timezone.utc
            )
            updated_at = created_at + timedelta(days=random.randint(0, 10))

            policy_id = f"POL-{pid_str[-4:]}" if has_ins else None
            provider = random_tpa_name() if has_ins else None

            cur.execute(
                """
                INSERT INTO patients (
                    hospital_id, patient_id, full_name, date_of_birth,
                    gender, phone_number, address_text,
                    has_insurance, insurance_policy_id, insurance_policy_provider,
                    created_at, updated_at
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                RETURNING patient_id, has_insurance, insurance_policy_provider
                """,
                (
                    "HOSP_001",
                    pid_str,
                    fake.name(),
                    dob,
                    random_gender(),
                    fake.phone_number(),
                    fake.address().replace("\n", ", "),
                    has_ins,
                    policy_id,
                    provider,
                    created_at,
                    updated_at,
                ),
            )
            patients.append(cur.fetchone())

        print("Seeding ENCOUNTERS & RELATED TABLES...")
        global_encounter_counter = 0

        for patient in patients:
            patient_id, has_insurance, policy_provider = patient

            # some patients may have 0 IP admissions
            if random.random() < 0.2:
                num_encounters = 0
            else:
                num_encounters = random.randint(1, MAX_ENCOUNTERS_PER_PATIENT)

            for _ in range(num_encounters):
                # Decide department, ward, etc.
                dept = random_department()
                ward = random_ward()
                bed_no = f"{random.randint(1, 10)}-{random.randint(1, 30)}"
                attendant_id = pick_attendant_for_department(dept)

                # --- LOS depends a bit on department/ward ---
                if ward == "ICU" or dept in ["Oncology", "Nephrology"]:
                    los_days = random.randint(5, 14)
                else:
                    los_days = random.randint(1, 7)

                admission_dt = fake.date_time_between(
                    start_date="-90d", end_date="-5d", tzinfo=timezone.utc
                )

                discharge_order_dt = admission_dt + timedelta(
                    days=los_days, hours=random.randint(6, 18)
                )
                discharge_dt = discharge_order_dt + timedelta(
                    minutes=random.randint(20, 240)
                )


                is_surgery = random.random() < 0.4
                surgery_type = random_surgery_type() if is_surgery else None
                diagnosis = random_diagnosis()

                # IMPORTANT: ENCOUNTER NUMBER – non-null and explicit
                encounter_number = f"ENC-{global_encounter_counter:06d}"

                cur.execute(
                    """
                    INSERT INTO encounters (
                        patient_id, encounter_number, admission_datetime,
                        discharge_order_datetime, discharge_datetime,
                        department, ward, bed_no, attendant_id,
                        admission_type, status, is_surgery_done,
                        surgery_type, diagnosis, created_at, updated_at
                    )
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    RETURNING encounter_id
                    """,
                    (
                        patient_id,
                        encounter_number,            # ✅ NOT NULL
                        admission_dt,
                        discharge_order_dt,
                        discharge_dt,
                        dept,
                        ward,
                        bed_no,
                        attendant_id,
                        random_admission_type(),
                        random.choice(["active", "discharged"]),
                        is_surgery,
                        surgery_type,
                        diagnosis,
                        admission_dt,
                        discharge_dt,
                    ),
                )
                encounter_id = cur.fetchone()[0]

                # ---------- CLINICAL NOTES ----------
                for _ in range(random.randint(MIN_NOTES_PER_ENCOUNTER, MAX_NOTES_PER_ENCOUNTER)):
                    note_time = fake.date_time_between(
                        start_date=admission_dt,
                        end_date=discharge_dt,
                        tzinfo=timezone.utc,
                    )
                    cur.execute(
                        """
                        INSERT INTO clinical_notes (
                            encounter_id, note_type, attendant_id, note_text, created_at
                        )
                        VALUES (%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            random.choice(["Admission Note", "Progress Note", "Pre-op", "Post-op"]),
                            pick_attendant_for_department(dept),
                            fake.paragraph(nb_sentences=3),
                            note_time,
                        ),
                    )

                # ---------- VITAL SIGNS ----------
                for _ in range(random.randint(MIN_VITALS_PER_ENCOUNTER, MAX_VITALS_PER_ENCOUNTER)):
                    recorded_at = fake.date_time_between(
                        start_date=admission_dt,
                        end_date=discharge_dt,
                        tzinfo=timezone.utc,
                    )
                    systolic = random.randint(90, 180)
                    diastolic = random.randint(60, 110)
                    cur.execute(
                        """
                        INSERT INTO vital_signs (
                            encounter_id, recorded_at, attendant_id,
                            temp_c, bp_systolic, bp_diastolic,
                            heart_rate, respiratory_rate, spo2, notes
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            recorded_at,
                            pick_attendant_for_department(dept),
                            random_temp(),
                            systolic,
                            diastolic,
                            random.randint(60, 130),
                            random.randint(12, 30),
                            random_spo2(),
                            fake.sentence(nb_words=8),
                        ),
                    )

                # ---------- MEDICATIONS ----------
                for _ in range(random.randint(MIN_MEDS_PER_ENCOUNTER, MAX_MEDS_PER_ENCOUNTER)):
                    med_name = random_med_name()
                    start_dt = fake.date_time_between(
                        start_date=admission_dt,
                        end_date=discharge_dt - timedelta(hours=12),
                        tzinfo=timezone.utc,
                    )
                    end_dt = start_dt + timedelta(days=random.randint(1, 5))
                    is_discharge_med = random.random() < 0.3

                    cur.execute(
                        """
                        INSERT INTO medications (
                            encounter_id, medicine_name, dose, route, frequency,
                            start_datetime, end_datetime, is_discharge_med,
                            discharge_med_instructions, attendant_id
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            med_name,
                            random.choice(["500mg", "650mg", "1g", "40mg", "20mg"]),
                            random.choice(["PO", "IV", "IM", "SC"]),
                            random.choice(["1-0-1", "1-1-1", "0-1-1", "1-0-0"]),
                            start_dt,
                            end_dt,
                            is_discharge_med,
                            "Continue after discharge as advised" if is_discharge_med else None,
                            pick_attendant_for_department(dept),
                        ),
                    )

                # ---------- LAB RESULTS ----------
                for _ in range(random.randint(MIN_LABS_PER_ENCOUNTER, MAX_LABS_PER_ENCOUNTER)):
                    test_name, unit, (low, high) = random_lab_test()
                    value = round(random.uniform(low, high), 2)
                    is_abnormal = value < low or value > high
                    result_dt = fake.date_time_between(
                        start_date=admission_dt,
                        end_date=discharge_dt,
                        tzinfo=timezone.utc,
                    )

                    cur.execute(
                        """
                        INSERT INTO lab_results (
                            encounter_id, test_name, result_value,
                            unit, is_abnormal, result_datetime, status
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            test_name,
                            str(value),
                            unit,
                            is_abnormal,
                            result_dt,
                            random.choice(["Final", "Preliminary"]),
                        ),
                    )

                # ---------- RADIOLOGY ----------
                if random.random() < 0.7:
                    modality = random.choice(["X-Ray", "CT", "MRI", "USG"])
                    radiology_dt = fake.date_time_between(
                        start_date=admission_dt,
                        end_date=discharge_dt,
                        tzinfo=timezone.utc,
                    )
                    is_abnormal = random.random() < 0.4

                    cur.execute(
                        """
                        INSERT INTO radiology_reports (
                            encounter_id, modality, report_text,
                            report_datetime, attendant_id, is_abnormal
                        )
                        VALUES (%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            modality,
                            fake.paragraph(nb_sentences=3),
                            radiology_dt,
                            pick_attendant_for_department(dept),
                            is_abnormal,
                        ),
                    )

                # ---------- PROCEDURES ----------
                num_procs = random.randint(MIN_PROCS_PER_ENCOUNTER, MAX_PROCS_PER_ENCOUNTER)
                for _ in range(num_procs):
                    proc_date = (admission_dt + timedelta(days=random.randint(0, los_days))).date()
                    cur.execute(
                        """
                        INSERT INTO procedures (
                            encounter_id, procedure_name, procedure_date,
                            attendant_id, anesthesia_type, findings,
                            duration_hrs, procedure_text
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            random_surgery_type(),
                            proc_date,
                            pick_attendant_for_department(dept),
                            random.choice(["General", "Spinal", "Local", "MAC"]),
                            fake.sentence(nb_words=10),
                            round(random.uniform(1.0, 5.0), 2),
                            fake.paragraph(nb_sentences=4),
                        ),
                    )

                # Bill amount a bit higher for ICU / surgery
                base_min, base_max = (20000, 300000)
                if ward == "ICU":
                    base_min, base_max = (80000, 400000)
                elif dept in ["Cardiology", "Surgery", "Oncology"]:
                    base_min, base_max = (50000, 350000)

                gross = random.randint(base_min, base_max)
                discount = random.randint(0, int(gross * 0.2))
                net = gross - discount

                # TPA more common in Private/Semi-Private & high bills
                if has_insurance and (ward in ["Private", "Semi-Private"] or gross > 150000):
                    payment_method = "TPA" if random.random() < 0.75 else "Cash"
                else:
                    payment_method = "TPA" if (has_insurance and random.random() < 0.3) else "Cash"

                tpa_name = policy_provider if payment_method == "TPA" else None


                bill_status = random.choice(["draft", "pending", "paid"])
                bill_created = discharge_order_dt - timedelta(hours=random.randint(1, 12))
                bill_updated = discharge_dt

                cur.execute(
                    """
                    INSERT INTO bills (
                        encounter_id, bill_number, gross_amount_inr,
                        discounts_inr, net_amount_inr,
                        payment_method, tpa_name, status,
                        created_at, updated_at
                    )
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    RETURNING bill_id
                    """,
                    (
                        encounter_id,
                        f"BILL-{100000 + encounter_id}",
                        float(gross),
                        float(discount),
                        float(net),
                        payment_method,
                        tpa_name,
                        bill_status,
                        bill_created,
                        bill_updated,
                    ),
                )
                bill_id = cur.fetchone()[0]

                # ---------- BILL LINE ITEMS ----------
                remaining = net
                num_items = random.randint(3, 7)
                for idx in range(num_items):
                    if idx == num_items - 1:
                        amount = remaining
                    else:
                        amount = round(random.uniform(0.05, 0.25) * remaining, 2)
                        remaining -= amount

                    qty = random.randint(1, 5)
                    unit_price = round(amount / max(qty, 1), 2)

                    cur.execute(
                        """
                        INSERT INTO bill_line_items (
                            bill_id, code, description,
                            quantity, unit_price_inr, amount_inr
                        )
                        VALUES (%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            bill_id,
                            f"SRV-{random.randint(100,999)}",
                            random.choice(
                                [
                                    "Room Rent",
                                    "Nursing Charges",
                                    "Consultation",
                                    "OT Charges",
                                    "Pharmacy",
                                    "Lab Investigations",
                                ]
                            ),
                            qty,
                            float(unit_price),
                            float(amount),
                        ),
                    )

                # ---------- PAYMENTS ----------
                pay_status = random_payment_status()
                paid_at = (
                    discharge_dt - timedelta(hours=random.randint(0, 4))
                    if pay_status == "success"
                    else None
                )
                paid_amount = float(net) if pay_status == "success" else float(net * 0.5)

                cur.execute(
                    """
                    INSERT INTO payments (
                        bill_id, payment_type, amount_inr,
                        status, paid_at, transaction_ref
                    )
                    VALUES (%s,%s,%s,%s,%s,%s)
                    """,
                    (
                        bill_id,
                        "TPA" if payment_method == "TPA" else "Patient",
                        paid_amount,
                        pay_status,
                        paid_at,
                        f"TXN-{fake.uuid4()[:8]}",
                    ),
                )

                # ---------- INSURANCE POLICY (if TPA) ----------
                if payment_method == "TPA":
                    claim_status = random_insurance_status()
                    submitted_at = discharge_order_dt - timedelta(hours=random.randint(6, 24))
                    approved_at = (
                        submitted_at + timedelta(hours=random.randint(4, 24))
                        if claim_status == "approved"
                        else None
                    )
                    rejected_at = (
                        submitted_at + timedelta(hours=random.randint(4, 24))
                        if claim_status == "rejected"
                        else None
                    )
                    approved_amount = (
                        float(net * random.uniform(0.5, 1.0)) if claim_status == "approved" else 0.0
                    )

                    cur.execute(
                        """
                        INSERT INTO insurance_policy (
                            encounter_id, insurance_policy_provider,
                            claim_number, status, submitted_at,
                            approved_at, rejected_at, approved_amount_inr, remarks
                        )
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            encounter_id,
                            tpa_name,
                            f"CLM-{200000 + encounter_id}",
                            claim_status,
                            submitted_at,
                            approved_at,
                            rejected_at,
                            approved_amount,
                            fake.sentence(nb_words=8),
                        ),
                    )

                # ---------- DISCHARGES ----------
                cur.execute(
                    """
                    INSERT INTO discharges (
                        encounter_id, discharge_ordered_by,
                        discharge_processed_by, discharge_notes, created_at
                    )
                    VALUES (%s,%s,%s,%s,%s)
                    """,
                    (
                        encounter_id,
                        attendant_id,
                        pick_attendant_for_department(dept),
                        fake.paragraph(nb_sentences=3),
                        discharge_dt,
                    ),
                )

        conn.commit()
        print("✅ Seeding completed successfully.")

    except Exception as e:
        conn.rollback()
        print("❌ Error seeding data:", e)
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    seed_data()
