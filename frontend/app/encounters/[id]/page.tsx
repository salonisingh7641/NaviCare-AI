"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import styles from "./page.module.css";
import {
  mockEncounterDetail,
  mockProcedures,
  mockMeds,
  mockTPAPrediction,
} from "../../../lib/mockData";

type DischargeForm = {
  finalDiagnosis: string;
  proceduresSummary: string;
  dischargeMeds: string;
  paymentMethod: "Cash" | "TPA";
  tpaName?: string;
};

export default function EncounterPage() {
  const params = useParams();
  const encounterId = params?.id as string;

  const [detail, setDetail] = useState(mockEncounterDetail);
  const [form, setForm] = useState<DischargeForm>({
    finalDiagnosis: mockEncounterDetail.diagnosis,
    proceduresSummary: mockProcedures,
    dischargeMeds: mockMeds,
    paymentMethod: mockEncounterDetail.paymentMethod as "Cash" | "TPA",
    tpaName: mockEncounterDetail.tpaName,
  });
  const [tpaEta, setTpaEta] = useState<string | null>(null);
  const [draft, setDraft] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // TODO: fetch real encounter by id: GET /api/encounters/:id -> backend
    setDetail(mockEncounterDetail);
  }, [encounterId]);

  const handleGenerate = async () => {
    setLoading(true);
    setDraft(null);
    // TODO: POST /api/encounters/:id/generate-summary with payload {finalDiagnosis, proceduresSummary, dischargeMeds, paymentMethod, tpaName}
    await new Promise((r) => setTimeout(r, 800));
    setDraft(
      `Draft summary for ${detail.patientName} with diagnosis "${form.finalDiagnosis}". (Stubbed; wire to backend agent.)`
    );
    if (form.paymentMethod === "TPA") {
      setTpaEta(mockTPAPrediction);
    }
    setLoading(false);
  };

  const handleSaveRequest = async () => {
    // TODO: POST /api/encounters/:id/discharge-request to persist form values
    await new Promise((r) => setTimeout(r, 400));
    alert("Saved discharge request (stub).");
  };

  return (
    <main className={styles.container}>
      <header className={styles.header}>
        <div>
          <p className={styles.kicker}>Encounter #{encounterId}</p>
          <h1>{detail.patientName}</h1>
          <p className={styles.sub}>
            UHID: {detail.patientId} • Dept: {detail.department} • Bed:{" "}
            {detail.ward} {detail.bedNo}
          </p>
        </div>
        <Link href="/dashboard" className={styles.link}>
          Back to queue
        </Link>
      </header>

      <section className={styles.grid}>
        <div className={styles.panel}>
          <h3>Core data</h3>
          <label>
            Final diagnosis
            <textarea
              value={form.finalDiagnosis}
              onChange={(e) =>
                setForm((f) => ({ ...f, finalDiagnosis: e.target.value }))
              }
            />
          </label>
          <label>
            Procedures performed (summary)
            <textarea
              value={form.proceduresSummary}
              onChange={(e) =>
                setForm((f) => ({ ...f, proceduresSummary: e.target.value }))
              }
            />
          </label>
          <label>
            Discharge medications
            <textarea
              value={form.dischargeMeds}
              onChange={(e) =>
                setForm((f) => ({ ...f, dischargeMeds: e.target.value }))
              }
            />
          </label>
        </div>

        <div className={styles.panel}>
          <h3>Payment method</h3>
          <div className={styles.row}>
            <label className={styles.radio}>
              <input
                type="radio"
                name="payment"
                value="Cash"
                checked={form.paymentMethod === "Cash"}
                onChange={() =>
                  setForm((f) => ({ ...f, paymentMethod: "Cash", tpaName: "" }))
                }
              />
              Cash
            </label>
            <label className={styles.radio}>
              <input
                type="radio"
                name="payment"
                value="TPA"
                checked={form.paymentMethod === "TPA"}
                onChange={() =>
                  setForm((f) => ({ ...f, paymentMethod: "TPA" }))
                }
              />
              TPA
            </label>
          </div>
          {form.paymentMethod === "TPA" && (
            <label>
              TPA name
              <input
                value={form.tpaName || ""}
                onChange={(e) =>
                  setForm((f) => ({ ...f, tpaName: e.target.value }))
                }
                placeholder="MediAssist / Star / HDFC etc."
              />
            </label>
          )}

          <div className={styles.actions}>
            <button onClick={handleSaveRequest} className={styles.outline}>
              Save request
            </button>
            <button onClick={handleGenerate} disabled={loading}>
              {loading ? "Generating..." : "Generate draft"}
            </button>
          </div>
          {tpaEta && (
            <p className={styles.hint}>
              Predicted TPA clearance in: <strong>{tpaEta}</strong>
            </p>
          )}
        </div>
      </section>

      <section className={styles.panel}>
        <div className={styles.panelHead}>
          <h3>Draft summary</h3>
          <button className={styles.outline}>Send for consultant review</button>
        </div>
        {draft ? (
          <div className={styles.draftBox}>{draft}</div>
        ) : (
          <p className={styles.muted}>Run “Generate draft” to see output.</p>
        )}
      </section>

      <section className={styles.panel}>
        <div className={styles.panelHead}>
          <h3>Finalize</h3>
          <div className={styles.actions}>
            <button className={styles.outline}>Download PDF</button>
            <button className={styles.primary}>Finalize & Save</button>
          </div>
        </div>
        <p className={styles.muted}>
          Finalize will call backend: POST /encounters/:id/finalize and mark the
          discharge complete; clock stop can be triggered afterward.
        </p>
      </section>
    </main>
  );
}
