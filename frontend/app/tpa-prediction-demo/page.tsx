"use client";

import { useMemo, useState } from "react";
import styles from "./page.module.css";

type Tpa = {
  name: string;
  baselineMinutes: number;
};

const tpas: Tpa[] = [
  { name: "MediAssist", baselineMinutes: 170 },
  { name: "Star Health", baselineMinutes: 150 },
  { name: "FHPL", baselineMinutes: 185 },
  { name: "Paramount", baselineMinutes: 210 },
];

const diagnoses = [
  { label: "Cardiology - ACS", factor: 1.0 },
  { label: "Orthopedics - Post-op", factor: 0.9 },
  { label: "Neurology - Stroke", factor: 1.1 },
  { label: "General Medicine", factor: 0.8 },
];

function formatEta(minutes: number) {
  const hrs = Math.floor(minutes / 60);
  const mins = Math.round(minutes % 60);
  return `${hrs}h ${mins.toString().padStart(2, "0")}m`;
}

export default function TpaPredictionDemo() {
  const [tpaName, setTpaName] = useState(tpas[0].name);
  const [diagnosis, setDiagnosis] = useState(diagnoses[0].label);
  const [docMinutes, setDocMinutes] = useState(30);
  const [variant, setVariant] = useState(0);

  const prediction = useMemo(() => {
    const tpa = tpas.find((t) => t.name === tpaName) || tpas[0];
    const diag = diagnoses.find((d) => d.label === diagnosis) || diagnoses[0];
    // simple mock: baseline * factor + a small variant spread
    const spread = [-15, 0, 12][variant] ?? 0;
    const predicted = Math.max(60, tpa.baselineMinutes * diag.factor + spread);
    const reminder = Math.max(10, predicted - docMinutes);
    return {
      predictedMinutes: predicted,
      reminderMinutes: reminder,
    };
  }, [tpaName, diagnosis, docMinutes, variant]);

  return (
    <main className={styles.shell}>
      <header className={styles.hero}>
        <div>
          <p className={styles.kicker}>Frontend-only mock</p>
          <h1>TPA payment prediction (demo)</h1>
          <p className={styles.sub}>
            This page mirrors the insurance prediction piece of the journey (Step
            4B/5B). No backend calls are made.
          </p>
        </div>
        <div className={styles.badge}>Prediction only</div>
      </header>

      <section className={styles.grid}>
        <div className={styles.card}>
          <h3>Input (mock)</h3>
          <label className={styles.label}>
            TPA
            <select value={tpaName} onChange={(e) => setTpaName(e.target.value)}>
              {tpas.map((t) => (
                <option key={t.name} value={t.name}>
                  {t.name}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.label}>
            Diagnosis bucket
            <select
              value={diagnosis}
              onChange={(e) => setDiagnosis(e.target.value)}
            >
              {diagnoses.map((d) => (
                <option key={d.label} value={d.label}>
                  {d.label}
                </option>
              ))}
            </select>
          </label>

          <label className={styles.label}>
            Your documentation time (mins)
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
              {["Optimistic", "Typical", "Cautious"].map((label, idx) => (
                <button
                  key={label}
                  className={`${styles.pill} ${
                    variant === idx ? styles.active : ""
                  }`}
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
          <h3>Predicted clearance</h3>
          <p className={styles.eta}>{formatEta(prediction.predictedMinutes)}</p>
          <p className={styles.meta}>
            Based on historical patterns for {tpaName} with {diagnosis}.
          </p>
          <div className={styles.chips}>
            <span className={styles.chip}>
              Step 4B: TPA time prediction (mocked)
            </span>
            <span className={styles.chip}>No API calls</span>
          </div>
        </div>

        <div className={styles.card}>
          <h3>Coordination trigger</h3>
          <p className={styles.highlight}>
            Start documentation {Math.round(prediction.reminderMinutes)} mins from now
            to land just before payment.
          </p>
          <p className={styles.meta}>
            Step 5B: reminder scheduled earlier than predicted clearance so
            sheet prep overlaps waiting time.
          </p>
        </div>
      </section>
    </main>
  );
}
