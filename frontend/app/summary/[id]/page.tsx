"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import DischargeSummary, { DischargeSummaryData } from "../../../components/ui/DischargeSummary";
import styles from "./page.module.css";

// Mock data shaped exactly like backend summary_json. Replace with API response.
const mockSummaryTpaPending: DischargeSummaryData = {
  patient_details: {
    patient: {
      full_name: "Rahul Sharma",
      gender: "Male",
      patient_id: "UHID12345",
      contact_number: "+91-98765-43210",
      address: "Bandra East, Mumbai",
    },
    patient_age: 48,
  },
  encounter_details: {
    encounter_id: 1,
    admitted_at: "2025-11-20 09:30",
    discharged_at: "2025-11-28 15:15",
    department: "Cardiology",
    ward: "Private",
    bed_no: "3-12",
    discharge_status: "Discharge ordered",
  },
  treating_team: {
    primary_consultant_name: "Dr. Ananya Menon",
    attending_doctor_name: "Dr. Karan Patel",
    nursing_incharge_name: "Sister Rhea",
  },
  clinical_summary: {
    chief_complaints:
      "Chest pain radiating to left arm, shortness of breath on exertion for 3 days.",
    history:
      "Known diabetic for 8 years on Metformin. No prior cardiac events. Presented to ED with ACS symptoms.",
    examination: {
      general: "Afebrile, oriented, no pallor or edema.",
      systemic: "CVS: S1 S2 heard, no murmurs. RS: Clear bilaterally.",
    },
    final_diagnosis_text: "Acute Coronary Syndrome (NSTEMI) with Type 2 Diabetes Mellitus.",
  },
  hospital_course:
    "Admitted to CCU, started on dual antiplatelet therapy and statin. Underwent diagnostic angiography on day 2 showing non-critical lesions; managed medically. Glycemic control optimized. Mobilized gradually and remained hemodynamically stable.",
  procedures: [
    {
      procedure_name: "Diagnostic coronary angiography",
      performed_on: "2025-11-22",
      performed_by: "Dr. Ananya Menon",
      status: "Completed",
      notes: "No critical stenosis; medical management advised.",
    },
  ],
  key_labs: [
    {
      test_name: "Troponin I",
      value: "0.28 ng/mL (elevated)",
      reference_range: "<0.04",
      collected_at: "2025-11-20 10:00",
    },
    {
      test_name: "HbA1c",
      value: "7.6%",
      reference_range: "4.0-5.6",
      collected_at: "2025-11-21 08:00",
    },
  ],
  radiology: [
    {
      study: "Chest X-ray PA view",
      impression: "Normal cardiac silhouette, clear lung fields.",
      reported_at: "2025-11-20 12:00",
    },
    {
      study: "Echocardiography",
      impression: "EF 55%, no regional wall motion abnormalities.",
      reported_at: "2025-11-21 11:30",
    },
  ],
  vital_signs_last: {
    bp: "124/78 mmHg",
    hr: "76 bpm",
    spo2: "98%",
    temp: "98.4°F",
    rr: "16/min",
    time_recorded: "2025-11-28 14:50",
  },
  discharge_medications: [
    {
      drug_name: "Aspirin",
      dose: "75 mg",
      route: "PO",
      frequency: "OD",
      duration: "6 months",
      remarks: "After breakfast",
    },
    {
      drug_name: "Clopidogrel",
      dose: "75 mg",
      route: "PO",
      frequency: "OD",
      duration: "6 months",
      remarks: "Evening dose",
    },
    {
      drug_name: "Atorvastatin",
      dose: "40 mg",
      route: "PO",
      frequency: "HS",
      duration: "Ongoing",
    },
    {
      drug_name: "Metformin",
      dose: "500 mg",
      route: "PO",
      frequency: "BD",
      duration: "Ongoing",
      remarks: "With meals",
    },
  ],
  discharge_advice: {
    general: "Avoid strenuous activity for 2 weeks; maintain medication adherence.",
    diet: "Low salt, low fat diet; adequate hydration; small frequent meals.",
    activity: "Gradual ambulation; avoid heavy lifting for 4 weeks.",
    red_flags:
      "Return immediately for chest pain, shortness of breath, palpitations, syncope, or profuse sweating.",
  },
  follow_up: [
    {
      when: "2025-12-05",
      department: "Cardiology OPD",
      reason: "Post-discharge review",
      notes: "Bring BP and blood sugar log.",
    },
    {
      when: "2026-01-15",
      department: "Endocrinology",
      reason: "Glycemic control review",
    },
  ],
  billing_insurance: {
    payment_method: "TPA",
    tpa_name: "MediAssist",
    bill_number: "BILL-2025-234",
    gross_amount_inr: 120000,
    discounts_inr: 5000,
    net_amount_inr: 115000,
    insurance_claim_number: "CLM1234567",
    claim_status: "Approved",
    approved_amount_inr: 90000,
    patient_payable_amount: 25000,
    bill_status: "Settled",
    payments: [
      { amount_inr: 15000, mode: "Card", paid_at: "2025-11-28 12:30" },
      { amount_inr: 10000, mode: "UPI", paid_at: "2025-11-28 14:00" },
    ],
  },
  workflow_meta: {
    discharge_request_id: 101,
    documentation_minutes: 45,
    tpa_clearance_minutes: 60,
    total_tat_minutes: 125,
    expected_ready_datetime: "2025-11-28 13:30",
    reminder_datetime: "2025-11-28 12:30",
    discharge_ordered_by: "Dr. Ananya Menon",
    discharge_processed_by: "Vijay (Discharge Desk)",
    discharge_notes: "TPA clearance obtained. Patient counselled.",
  },
  signatures: {
    consultant_name: "Dr. Ananya Menon",
    consultant_sign_datetime: "2025-11-28T15:00:00Z",
    prepared_by_name: "Vijay Sharma",
    prepared_by_role: "Discharge Officer",
    prepared_by_sign_datetime: "2025-11-28T14:40:00Z",
    patient_or_guardian_name: "Rahul Sharma",
    relationship: "Self",
    ack_datetime: "2025-11-28T14:50:00Z",
  },
  contact_info: {
    hospital_helpline_number: "+91-1800-123-456",
    department_contact: "+91-22-1234-5678",
    emergency_number: "108",
  },
};

const mockSummaryTpaCleared: DischargeSummaryData = {
  ...mockSummaryTpaPending,
  billing_insurance: {
    ...mockSummaryTpaPending.billing_insurance,
    bill_status: "Cleared",
    payments: [
      { amount_inr: 115000, mode: "TPA", paid_at: "2025-11-28 14:05" },
    ],
  },
  workflow_meta: {
    ...mockSummaryTpaPending.workflow_meta,
    discharge_notes: "TPA payment cleared. Proceed to sheet generation.",
  },
};

const mockSummaryCash: DischargeSummaryData = {
  ...mockSummaryTpaPending,
  billing_insurance: {
    payment_method: "Cash",
    tpa_name: undefined,
    bill_number: "BILL-2025-987",
    gross_amount_inr: 45000,
    discounts_inr: 2000,
    net_amount_inr: 43000,
    insurance_claim_number: undefined,
    claim_status: "N/A",
    approved_amount_inr: 0,
    patient_payable_amount: 43000,
    bill_status: "Settled",
    payments: [{ amount_inr: 43000, mode: "Cash", paid_at: "2025-11-27 18:10" }],
  },
};

function getMockSummaryById(id?: string): DischargeSummaryData {
  if (id === "1") return mockSummaryTpaPending;
  if (id === "2") return mockSummaryTpaCleared;
  return mockSummaryCash;
}

export default function SummaryPage() {
  const { id } = useParams();
  const [isLoading, setIsLoading] = useState(true);
  const [summaryData, setSummaryData] = useState<DischargeSummaryData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isTpaPredicting, setIsTpaPredicting] = useState(false);
  const [predictedMinutes, setPredictedMinutes] = useState<number | null>(null);
  const [showClearedModal, setShowClearedModal] = useState(false);

  useEffect(() => {
    // In a real app, you would fetch the data from your API
    const fetchData = async () => {
      try {
        // TODO: Replace with actual API call
        // const response = await fetch(`/api/summaries/${id}`);
        // if (!response.ok) throw new Error('Failed to fetch summary');
        // const data = await response.json();
        
        // Using mock data for now
        setTimeout(() => {
          setSummaryData(getMockSummaryById(id as string | undefined));
          setIsLoading(false);
        }, 500);
      } catch (err) {
        setError('Failed to load discharge summary');
        setIsLoading(false);
        console.error('Error fetching summary:', err);
      }
    };

    fetchData();
  }, [id]);

  useEffect(() => {
    if (!summaryData) return;
    const payMethod = summaryData.billing_insurance?.payment_method?.toLowerCase();
    const hasTpa = payMethod === "tpa" || !!summaryData.billing_insurance?.tpa_name;
    const isWaitingOnly = id === "1" && hasTpa;
    const isClearedFlow = id === "2" && hasTpa;

    if (!hasTpa) {
      setIsTpaPredicting(false);
      return;
    }

    const base = 168.5;
    const spread = summaryData.billing_insurance?.tpa_name === "MediAssist" ? -8 : 0;
    setPredictedMinutes(Math.max(60, base + spread));

    if (isWaitingOnly) {
      setIsTpaPredicting(true);
      return;
    }

    if (isClearedFlow) {
      setIsTpaPredicting(false);
      setShowClearedModal(true);
      const t = setTimeout(() => setShowClearedModal(false), 1300);
      return () => clearTimeout(t);
    }

    setIsTpaPredicting(true);
    const timer = setTimeout(() => setIsTpaPredicting(false), 1400);
    return () => clearTimeout(timer);
  }, [summaryData, id]);

  const formatEta = (mins: number | null) => {
    if (mins == null) return "—";
    const h = Math.floor(mins / 60);
    const m = Math.round(mins % 60)
      .toString()
      .padStart(2, "0");
    return `${h}h ${m}m`;
  };

  if (isLoading) {
    return (
      <div className={styles.loadingContainer}>
        <div className={styles.spinner}></div>
        <p>Loading discharge summary...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className={styles.errorContainer}>
        <h2>Error</h2>
        <p>{error}</p>
      </div>
    );
  }

  const isWaitingOnly = isTpaPredicting && id === "1";

  if (isWaitingOnly) {
    return (
      <div className={styles.fullscreenOverlay}>
        <div className={styles.bufferCard}>
          <div className={styles.spinner}></div>
          <h2>Predicting TPA clearance time</h2>
          <p className={styles.tpaMeta}>
            Payment method: TPA ({summaryData?.billing_insurance?.tpa_name || "—"})
          </p>
          <p className={styles.tpaEta}>ETA: {formatEta(predictedMinutes)}</p>
          <p className={styles.tpaMetaSmall}>
            We’ll notify once payment clears. Discharge prep has started in parallel.
          </p>
          <button className={styles.exitButton} onClick={() => window.history.back()}>
            Close
          </button>
        </div>
      </div>
    );
  }

  if (isTpaPredicting) {
    return (
      <div className={styles.fullscreenOverlay}>
        <div className={styles.bufferCard}>
          <div className={styles.spinner}></div>
          <h2>Predicting TPA clearance time</h2>
          <p className={styles.tpaMeta}>
            Payment method: TPA ({summaryData?.billing_insurance?.tpa_name || "—"})
          </p>
          <p className={styles.tpaEta}>ETA: {formatEta(predictedMinutes)}</p>
          <p className={styles.tpaMetaSmall}>
            Discharge sheet will generate after clearance.
          </p>
          <button className={styles.exitButton} onClick={() => window.history.back()}>
            Close
          </button>
        </div>
      </div>
    );
  }

  return (
    <main className={styles.container}>
      <div className={styles.actions}>
        <button 
          onClick={() => window.print()}
          className={styles.printButton}
        >
          Print Summary
        </button>
        <button 
          onClick={() => window.history.back()}
          className={styles.backButton}
        >
          Back to Dashboard
        </button>
      </div>
      
      {showClearedModal && (
        <div className={styles.overlay}>
          <div className={styles.successCard}>
            <div className={styles.tick}>✓</div>
            <h3>Payment cleared</h3>
            <p>TPA clearance received. Generating discharge sheet now.</p>
          </div>
        </div>
      )}

      {summaryData && <DischargeSummary summary={summaryData} />}
    </main>
  );
}
