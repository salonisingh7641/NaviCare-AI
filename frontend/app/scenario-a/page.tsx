"use client";

import { useMemo, useState } from "react";
import styles from "./page.module.css";

type Step = {
  tag: string;
  title: string;
  detail: string;
};

const steps: Step[] = [
  {
    tag: "Step 4A",
    title: "Automated sheet generation",
    detail: "NLP/template creates Summary, Hospital Course, Advice instantly from structured inputs.",
  },
  {
    tag: "Step 5A",
    title: "Consultant alert",
    detail: "Draft pushed to consultant for review while resident continues other tasks.",
  },
  {
    tag: "Step 6",
    title: "Final review & approval",
    detail: "Consultant signs off after edits; locks the discharge sheet.",
  },
  {
    tag: "Step 7",
    title: "PDF generation & print",
    detail: "Generate patient-facing PDF; share via print/email/SMS link.",
  },
  {
    tag: "Step 8",
    title: "Discharge clock stop",
    detail: "Admin marks patient departed; audit timer stops.",
  },
];

const diagnosisBuckets = ["General Medicine", "Cardiology - ACS", "Orthopedics - Post-op"];
const variantLabels = ["Optimistic", "Typical", "Cautious"];
const variantSpread = [-3, 0, 5];

export default function ScenarioAPage() {
  const [diagnosis, setDiagnosis] = useState(diagnosisBuckets[0]);
  const [variant, setVariant] = useState(1);
  const [active, setActive] = useState(0);

  const prep = useMemo(() => {
    const baseline = 10.359; // minutes from audit for general ward sheet prep
    const factor =
      diagnosis === "Cardiology - ACS" ? 1.1 : diagnosis === "Orthopedics - Post-op" ? 1.05 : 1.0;
    const spread = variantSpread[variant] ?? 0;
    const minutes = Math.max(5, baseline * factor + spread);
    return minutes;
  }, [diagnosis, variant]);

  const percentComplete = ((active + 1) / steps.length) * 100;

  return (
    <main className={styles.shell}>
      <header className={styles.hero}>
        <div>
          <p className={styles.kicker}>Scenario A · Cash / General Ward</p>
          <h1>Documentation speed-up (frontend mock)</h1>
          <p className={styles.sub}>
            Mirrors PDF Step 4A/5A focused on sheet generation and consultant review. No backend calls.
          </p>
        </div>
        <div className={styles.badge}>Frontend-only</div>
      </header>

      <section className={styles.inputs}>
        <div className={styles.card}>
          <h3>Mock inputs</h3>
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
          <h3>Auto sheet ETA (Step 4A)</h3>
          <p className={styles.eta}>{prep.toFixed(1)} mins</p>
          <p className={styles.meta}>
            Derived from audit mean (10.359 mins) adjusted for diagnosis and scenario spread.
          </p>
        </div>

        <div className={styles.card}>
          <h3>Consultant alert (Step 5A)</h3>
          <p className={styles.highlight}>
            Draft shared immediately after generation; consultant can review asynchronously.
          </p>
          <p className={styles.meta}>
            Resident stays in flow while consultant reviews; no external services invoked.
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
