"use client";

import { useMemo, useState } from "react";
import styles from "./page.module.css";

type Step = {
  title: string;
  detail: string;
  tag: string;
};

const steps: Step[] = [
  {
    title: "TPA time prediction",
    detail:
      "Estimate payment clearance from TPA + diagnosis pattern. (Mocked here, no backend call.)",
    tag: "Step 4B",
  },
  {
    title: "Coordination trigger",
    detail:
      "Schedule reminder for documentation to start before predicted clearance so prep overlaps waiting.",
    tag: "Step 5B",
  },
  {
    title: "Final review & approval",
    detail:
      "Consultant signs off the sheet after edits. Locks content for handover.",
    tag: "Step 6",
  },
  {
    title: "PDF generation & print",
    detail:
      "Produce patient-facing PDF; share via print/email/SMS link for handover.",
    tag: "Step 7",
  },
  {
    title: "Discharge clock stop",
    detail:
      "Admin marks patient departed; audit timer stops for official duration.",
    tag: "Step 8",
  },
];

const tpas = ["MediAssist", "Star Health", "FHPL", "Paramount"];
const diagnosisBuckets = ["Cardiology - ACS", "Neurology - Stroke", "Orthopedics - Post-op"];
const variantLabels = ["Optimistic", "Typical", "Cautious"];
const variantSpread = [-15, 0, 20];

function formatEta(minutes: number) {
  const hrs = Math.floor(minutes / 60);
  const mins = Math.round(minutes % 60);
  return `${hrs}h ${mins.toString().padStart(2, "0")}m`;
}

export default function ScenarioBPage() {
  const [tpa, setTpa] = useState(tpas[0]);
  const [diagnosis, setDiagnosis] = useState(diagnosisBuckets[0]);
  const [docMinutes, setDocMinutes] = useState(30);
  const [variant, setVariant] = useState(1);
  const [active, setActive] = useState(0);

  const prediction = useMemo(() => {
    const baseline = 170; // mean TPA clearance minutes from audit
    const factor =
      diagnosis === "Neurology - Stroke" ? 1.1 : diagnosis === "Orthopedics - Post-op" ? 0.9 : 1.0;
    const spread = variantSpread[variant] ?? 0;
    const predicted = Math.max(60, baseline * factor + spread);
    const reminder = Math.max(10, predicted - docMinutes);
    return { predicted, reminder };
  }, [diagnosis, docMinutes, variant]);

  const percentComplete = ((active + 1) / steps.length) * 100;

  return (
    <main className={styles.shell}>
      <header className={styles.hero}>
        <div>
          <p className={styles.kicker}>Scenario B · TPA / Private Ward</p>
          <h1>Payment prediction & coordination (frontend mock)</h1>
          <p className={styles.sub}>
            Mirrors the PDF journey: Step 4B (TPA prediction) and Step 5B
            (coordination trigger), followed by review, PDF, and clock stop. No backend calls.
          </p>
        </div>
        <div className={styles.badge}>Frontend-only</div>
      </header>

      <section className={styles.inputs}>
        <div className={styles.card}>
          <h3>Mock inputs</h3>
          <label className={styles.label}>
            TPA
            <select value={tpa} onChange={(e) => setTpa(e.target.value)}>
              {tpas.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.label}>
            Diagnosis bucket
            <select value={diagnosis} onChange={(e) => setDiagnosis(e.target.value)}>
              {diagnosisBuckets.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.label}>
            Documentation time (mins)
            <input
              type="number"
              min={10}
              max={180}
              value={docMinutes}
              onChange={(e) => setDocMinutes(Number(e.target.value) || 0)}
            />
          </label>

          <label className={styles.label}>
            Scenario variant
            <div className={styles.variantRow}>
              {variantLabels.map((label, idx) => (
                <button
                  key={label}
                  className={`${styles.pill} ${variant === idx ? styles.active : ""}`}
                  onClick={() => setVariant(idx)}
                  type="button"
                >
                  {label}
                </button>
              ))}
            </div>
          </label>
        </div>

        <div className={styles.card}>
          <h3>TPA prediction (Step 4B)</h3>
          <p className={styles.eta}>{formatEta(prediction.predicted)}</p>
          <p className={styles.meta}>
            Based on {tpa} and {diagnosis}. Using mocked audit baseline; no analytics call made.
          </p>
        </div>

        <div className={styles.card}>
          <h3>Coordination trigger (Step 5B)</h3>
          <p className={styles.highlight}>
            Start documentation {Math.round(prediction.reminder)} mins before predicted clearance.
          </p>
          <p className={styles.meta}>
            Ensures sheet prep overlaps TPA waiting; reminder is scheduled earlier than ETA.
          </p>
        </div>
      </section>

      <section className={styles.progressRow}>
        <div className={styles.progressBar}>
          <div className={styles.progress} style={{ width: `${percentComplete}%` }} />
        </div>
        <p className={styles.meta}>
          Step {active + 1} / {steps.length}
        </p>
      </section>

      <section className={styles.grid}>
        {steps.map((step, idx) => {
          const status =
            idx < active ? "done" : idx === active ? "active" : "pending";
          return (
            <article
              key={step.title}
              className={`${styles.stepCard} ${styles[status]}`}
              onClick={() => setActive(idx)}
            >
              <div className={styles.stepHeader}>
                <span className={styles.tag}>{step.tag}</span>
                <span className={styles.index}>Step {idx + 1}</span>
              </div>
              <h3>{step.title}</h3>
              <p className={styles.detail}>{step.detail}</p>
              <div className={styles.statusRow}>
                <span className={`${styles.dot} ${styles[status]}`} />
                <span className={styles.statusText}>
                  {status === "done"
                    ? "Completed"
                    : status === "active"
                    ? "In progress"
                    : "Pending"}
                </span>
              </div>
            </article>
          );
        })}
      </section>
    </main>
  );
}
