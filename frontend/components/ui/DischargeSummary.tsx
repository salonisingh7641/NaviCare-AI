import React from "react";
import styles from "./DischargeSummary.module.css";

export type DischargeSummaryData = {
  patient_details: {
    patient: Record<string, any>;
    patient_age?: number;
  };
  encounter_details: Record<string, any>;
  treating_team: {
    primary_consultant_name?: string;
    attending_doctor_name?: string;
    nursing_incharge_name?: string;
  };
  clinical_summary: {
    chief_complaints?: string;
    history?: string;
    examination?: {
      general?: string;
      systemic?: string;
    };
    final_diagnosis_text?: string;
  };
  hospital_course?: string;
  procedures: Array<{
    procedure_name?: string;
    performed_on?: string;
    performed_by?: string;
    notes?: string;
    status?: string;
  }>;
  key_labs: Array<{
    test_name?: string;
    value?: string;
    reference_range?: string;
    collected_at?: string;
  }>;
  radiology: Array<{
    study?: string;
    impression?: string;
    reported_at?: string;
  }>;
  vital_signs_last: {
    bp?: string;
    hr?: string;
    spo2?: string;
    temp?: string;
    rr?: string;
    time_recorded?: string;
  };
  discharge_medications: Array<{
    drug_name?: string;
    dose?: string;
    route?: string;
    frequency?: string;
    duration?: string;
    remarks?: string;
  }>;
  discharge_advice: {
    general?: string;
    diet?: string;
    activity?: string;
    red_flags?: string;
  };
  follow_up: Array<{
    when?: string;
    department?: string;
    reason?: string;
    notes?: string;
  }>;
  billing_insurance: Record<string, any>;
  workflow_meta: Record<string, any>;
  signatures: {
    consultant_name?: string;
    consultant_sign_datetime?: string;
    prepared_by_name?: string;
    prepared_by_role?: string;
    prepared_by_sign_datetime?: string;
    patient_or_guardian_name?: string;
    relationship?: string;
    ack_datetime?: string;
  };
  contact_info: {
    hospital_helpline_number?: string;
    department_contact?: string;
    emergency_number?: string;
  };
};

interface DischargeSummaryProps {
  summary: DischargeSummaryData;
}

const formatCurrency = (value?: number | string) => {
  if (value === null || value === undefined || value === "") return "—";
  const num = typeof value === "string" ? Number(value) : value;
  if (Number.isNaN(num)) return String(value);
  return `₹${num.toLocaleString("en-IN", { maximumFractionDigits: 2 })}`;
};

export default function DischargeSummary({ summary }: DischargeSummaryProps) {
  const patient = summary.patient_details?.patient || {};
  const encounter = summary.encounter_details || {};
  const advice = summary.discharge_advice || {};
  const vitals = summary.vital_signs_last || {};

  return (
    <div className={styles.summaryContainer}>
      <header className={styles.header}>
        <div>
          <p className={styles.subtitle}>Powered by Prompt &amp; Prejudice</p>
          <h1>NaviCare AI - Discharge Summary</h1>
        </div>
        {summary.contact_info?.hospital_helpline_number && (
          <p className={styles.contactLine}>
            Helpline: {summary.contact_info.hospital_helpline_number} | Dept:{" "}
            {summary.contact_info.department_contact || "N/A"} | Emergency:{" "}
            {summary.contact_info.emergency_number || "N/A"}
          </p>
        )}
      </header>

      <section className={`${styles.section} ${styles.patientInfo}`}>
        <h2>Patient &amp; Encounter</h2>
        <div className={styles.infoGrid}>
          <div>
            <p>
              <strong>Name:</strong> {patient.full_name || patient.name || "—"}
            </p>
            <p>
              <strong>Age:</strong> {summary.patient_details?.patient_age ?? "—"}
            </p>
            <p>
              <strong>Gender:</strong> {patient.gender || "—"}
            </p>
            <p>
              <strong>UHID:</strong> {patient.patient_id || patient.uhid || "—"}
            </p>
          </div>
          <div>
            <p>
              <strong>Admission:</strong> {encounter.admitted_at || "—"}
            </p>
            <p>
              <strong>Discharge:</strong> {encounter.discharged_at || "—"}
            </p>
            <p>
              <strong>Department/Ward:</strong>{" "}
              {encounter.department || "—"}{" "}
              {encounter.ward ? `• ${encounter.ward}` : ""}
            </p>
            <p>
              <strong>Bed:</strong> {encounter.bed_no || encounter.bed || "—"}
            </p>
          </div>
        </div>
      </section>

      <section className={styles.section}>
        <h2>Treating Team</h2>
        <div className={styles.infoGrid}>
          <div>
            <p>
              <strong>Primary Consultant:</strong>{" "}
              {summary.treating_team?.primary_consultant_name || "—"}
            </p>
            <p>
              <strong>Attending Doctor:</strong>{" "}
              {summary.treating_team?.attending_doctor_name || "—"}
            </p>
          </div>
          <div>
            <p>
              <strong>Nursing In-charge:</strong>{" "}
              {summary.treating_team?.nursing_incharge_name || "—"}
            </p>
            <p>
              <strong>Status:</strong> {encounter.discharge_status || "—"}
            </p>
          </div>
        </div>
      </section>

      <section className={styles.section}>
        <h2>Clinical Summary</h2>
        <div className={styles.stack}>
          <div>
            <p className={styles.subTitle}>Chief Complaints</p>
            <p>{summary.clinical_summary?.chief_complaints || "—"}</p>
          </div>
          <div>
            <p className={styles.subTitle}>History of Present Illness</p>
            <p>{summary.clinical_summary?.history || "—"}</p>
          </div>
          <div>
            <p className={styles.subTitle}>Examination</p>
            <p>
              <strong>General:</strong>{" "}
              {summary.clinical_summary?.examination?.general || "—"}
            </p>
            <p>
              <strong>Systemic:</strong>{" "}
              {summary.clinical_summary?.examination?.systemic || "—"}
            </p>
          </div>
          <div>
            <p className={styles.subTitle}>Final Diagnosis</p>
            <p>{summary.clinical_summary?.final_diagnosis_text || "—"}</p>
          </div>
        </div>
      </section>

      <section className={styles.section}>
        <h2>Hospital Course &amp; Events</h2>
        <p>{summary.hospital_course || "—"}</p>
      </section>

      <section className={styles.section}>
        <h2>Procedures</h2>
        {summary.procedures?.length ? (
          <table className={styles.dataTable}>
            <thead>
              <tr>
                <th>Date</th>
                <th>Procedure</th>
                <th>Performed By</th>
                <th>Status/Notes</th>
              </tr>
            </thead>
            <tbody>
              {summary.procedures.map((proc, idx) => (
                <tr key={idx}>
                  <td>{proc.performed_on || "—"}</td>
                  <td>{proc.procedure_name || "—"}</td>
                  <td>{proc.performed_by || "—"}</td>
                  <td>{proc.status || proc.notes || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className={styles.muted}>No procedures recorded.</p>
        )}
      </section>

      <section className={styles.section}>
        <h2>Key Labs</h2>
        {summary.key_labs?.length ? (
          <table className={styles.dataTable}>
            <thead>
              <tr>
                <th>Test</th>
                <th>Result</th>
                <th>Reference</th>
                <th>Collected</th>
              </tr>
            </thead>
            <tbody>
              {summary.key_labs.map((lab, idx) => (
                <tr key={idx}>
                  <td>{lab.test_name || "—"}</td>
                  <td>{lab.value || "—"}</td>
                  <td>{lab.reference_range || "—"}</td>
                  <td>{lab.collected_at || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className={styles.muted}>No labs added.</p>
        )}
      </section>

      <section className={styles.section}>
        <h2>Radiology</h2>
        {summary.radiology?.length ? (
          <table className={styles.dataTable}>
            <thead>
              <tr>
                <th>Study</th>
                <th>Impression</th>
                <th>Reported At</th>
              </tr>
            </thead>
            <tbody>
              {summary.radiology.map((study, idx) => (
                <tr key={idx}>
                  <td>{study.study || "—"}</td>
                  <td>{study.impression || "—"}</td>
                  <td>{study.reported_at || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className={styles.muted}>No radiology reports.</p>
        )}
      </section>

      <section className={styles.section}>
        <h2>Latest Vitals</h2>
        <div className={styles.vitalGrid}>
          <div className={styles.vitalCard}>
            <p className={styles.vitalLabel}>BP</p>
            <p className={styles.vitalValue}>{vitals.bp || "—"}</p>
          </div>
          <div className={styles.vitalCard}>
            <p className={styles.vitalLabel}>HR</p>
            <p className={styles.vitalValue}>{vitals.hr || "—"}</p>
          </div>
          <div className={styles.vitalCard}>
            <p className={styles.vitalLabel}>SpO2</p>
            <p className={styles.vitalValue}>{vitals.spo2 || "—"}</p>
          </div>
          <div className={styles.vitalCard}>
            <p className={styles.vitalLabel}>Temp</p>
            <p className={styles.vitalValue}>{vitals.temp || "—"}</p>
          </div>
          <div className={styles.vitalCard}>
            <p className={styles.vitalLabel}>RR</p>
            <p className={styles.vitalValue}>{vitals.rr || "—"}</p>
          </div>
          <div className={styles.vitalCard}>
            <p className={styles.vitalLabel}>Recorded</p>
            <p className={styles.vitalValue}>
              {vitals.time_recorded || "—"}
            </p>
          </div>
        </div>
      </section>

      <section className={styles.section}>
        <h2>Discharge Medications</h2>
        {summary.discharge_medications?.length ? (
          <table className={styles.dataTable}>
            <thead>
              <tr>
                <th>Drug</th>
                <th>Dose</th>
                <th>Route</th>
                <th>Frequency</th>
                <th>Duration</th>
                <th>Remarks</th>
              </tr>
            </thead>
            <tbody>
              {summary.discharge_medications.map((med, idx) => (
                <tr key={idx}>
                  <td>{med.drug_name || "—"}</td>
                  <td>{med.dose || "—"}</td>
                  <td>{med.route || "—"}</td>
                  <td>{med.frequency || "—"}</td>
                  <td>{med.duration || "—"}</td>
                  <td>{med.remarks || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className={styles.muted}>No discharge medications listed.</p>
        )}
      </section>

      <section className={styles.section}>
        <h2>Discharge Advice</h2>
        <div className={styles.stack}>
          <div>
            <p className={styles.subTitle}>General</p>
            <p>{advice.general || "—"}</p>
          </div>
          <div>
            <p className={styles.subTitle}>Diet</p>
            <p>{advice.diet || "—"}</p>
          </div>
          <div>
            <p className={styles.subTitle}>Activity</p>
            <p>{advice.activity || "—"}</p>
          </div>
          <div>
            <p className={styles.subTitle}>Red Flags</p>
            <p>{advice.red_flags || "—"}</p>
          </div>
        </div>
      </section>

      <section className={styles.section}>
        <h2>Follow-up Plan</h2>
        {summary.follow_up?.length ? (
          <ul className={styles.list}>
            {summary.follow_up.map((follow, idx) => (
              <li key={idx}>
                <strong>{follow.when || "When TBC"}</strong> —{" "}
                {follow.department || "Dept"} | {follow.reason || "Purpose"}{" "}
                {follow.notes ? `(${follow.notes})` : ""}
              </li>
            ))}
          </ul>
        ) : (
          <p className={styles.muted}>No follow-up added.</p>
        )}
      </section>

      <section className={styles.section}>
        <h2>Billing &amp; Insurance</h2>
        <div className={styles.infoGrid}>
          <div>
            <p>
              <strong>Payment Method:</strong>{" "}
              {summary.billing_insurance?.payment_method || "—"}
            </p>
            <p>
              <strong>TPA/Insurance:</strong>{" "}
              {summary.billing_insurance?.tpa_name ||
                summary.billing_insurance?.insurance_claim_number ||
                "—"}
            </p>
            <p>
              <strong>Bill #:</strong>{" "}
              {summary.billing_insurance?.bill_number || "—"}
            </p>
            <p>
              <strong>Bill Status:</strong>{" "}
              {summary.billing_insurance?.bill_status || "—"}
            </p>
          </div>
          <div>
            <p>
              <strong>Gross:</strong>{" "}
              {formatCurrency(summary.billing_insurance?.gross_amount_inr)}
            </p>
            <p>
              <strong>Discounts:</strong>{" "}
              {formatCurrency(summary.billing_insurance?.discounts_inr)}
            </p>
            <p>
              <strong>Net:</strong>{" "}
              {formatCurrency(summary.billing_insurance?.net_amount_inr)}
            </p>
            <p>
              <strong>Approved (Insurance):</strong>{" "}
              {formatCurrency(summary.billing_insurance?.approved_amount_inr)}
            </p>
            <p>
              <strong>Patient Payable:</strong>{" "}
              {formatCurrency(summary.billing_insurance?.patient_payable_amount)}
            </p>
          </div>
        </div>
        {summary.billing_insurance?.payments?.length ? (
          <div className={styles.payments}>
            <p className={styles.subTitle}>Payments</p>
            <ul className={styles.list}>
              {summary.billing_insurance.payments.map((pay: any, idx: number) => (
                <li key={idx}>
                  {formatCurrency(pay.amount || pay.amount_inr)} via{" "}
                  {pay.mode || pay.method || "—"} on {pay.time || pay.paid_at || "—"}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </section>

      <section className={styles.section}>
        <h2>Workflow &amp; TAT</h2>
        <div className={styles.infoGrid}>
          <div>
            <p>
              <strong>Discharge Request ID:</strong>{" "}
              {summary.workflow_meta?.discharge_request_id || "—"}
            </p>
            <p>
              <strong>Documentation (mins):</strong>{" "}
              {summary.workflow_meta?.documentation_minutes || "—"}
            </p>
            <p>
              <strong>TPA Clearance (mins):</strong>{" "}
              {summary.workflow_meta?.tpa_clearance_minutes || "—"}
            </p>
            <p>
              <strong>Total TAT (mins):</strong>{" "}
              {summary.workflow_meta?.total_tat_minutes || "—"}
            </p>
          </div>
          <div>
            <p>
              <strong>Expected Ready:</strong>{" "}
              {summary.workflow_meta?.expected_ready_datetime || "—"}
            </p>
            <p>
              <strong>Reminder:</strong>{" "}
              {summary.workflow_meta?.reminder_datetime || "—"}
            </p>
            <p>
              <strong>Ordered By:</strong>{" "}
              {summary.workflow_meta?.discharge_ordered_by || "—"}
            </p>
            <p>
              <strong>Processed By:</strong>{" "}
              {summary.workflow_meta?.discharge_processed_by || "—"}
            </p>
          </div>
        </div>
        {summary.workflow_meta?.discharge_notes && (
          <p className={styles.muted}>
            Notes: {summary.workflow_meta.discharge_notes}
          </p>
        )}
      </section>

      <section className={styles.section}>
        <h2>Signatures &amp; Acknowledgements</h2>
        <div className={styles.infoGrid}>
          <div>
            <p>
              <strong>Consultant:</strong>{" "}
              {summary.signatures?.consultant_name || "—"}
            </p>
            <p>
              <strong>Signed At:</strong>{" "}
              {summary.signatures?.consultant_sign_datetime || "—"}
            </p>
            <p>
              <strong>Prepared By:</strong>{" "}
              {summary.signatures?.prepared_by_name || "—"} (
              {summary.signatures?.prepared_by_role || "—"})
            </p>
          </div>
          <div>
            <p>
              <strong>Prepared At:</strong>{" "}
              {summary.signatures?.prepared_by_sign_datetime || "—"}
            </p>
            <p>
              <strong>Patient/Guardian:</strong>{" "}
              {summary.signatures?.patient_or_guardian_name || "—"} (
              {summary.signatures?.relationship || "—"})
            </p>
            <p>
              <strong>Acknowledged At:</strong>{" "}
              {summary.signatures?.ack_datetime || "—"}
            </p>
          </div>
        </div>
      </section>

      <section className={styles.section}>
        <h2>Contacts</h2>
        <div className={styles.infoGrid}>
          <p>
            <strong>Helpline:</strong>{" "}
            {summary.contact_info?.hospital_helpline_number || "—"}
          </p>
          <p>
            <strong>Department Contact:</strong>{" "}
            {summary.contact_info?.department_contact || "—"}
          </p>
          <p>
            <strong>Emergency:</strong>{" "}
            {summary.contact_info?.emergency_number || "—"}
          </p>
        </div>
      </section>

      <footer className={styles.footer}>
        <p>
          This discharge summary was generated by NaviCare AI - powered by
          Prompt &amp; Prejudice
        </p>
        <p>Date: {new Date().toLocaleDateString()}</p>
      </footer>
    </div>
  );
}
