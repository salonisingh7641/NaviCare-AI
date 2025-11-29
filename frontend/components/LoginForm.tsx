"use client";

import { useState } from "react";
import styles from "./LoginForm.module.css";

const DUMMY = { username: "demo@navicare.io", password: "demo123" };

export default function LoginForm({ onSuccess }: { onSuccess: () => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState<"idle" | "error" | "success">("idle");

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (username === DUMMY.username && password === DUMMY.password) {
      setStatus("success");
      onSuccess();
    } else {
      setStatus("error");
    }
  };

  return (
    <main className={styles.hero}>
      <section className={styles.card}>
        <div className={styles.header}>
          <div className={styles.badge}>NaviCare AI</div>
          <h1>Discharge Summary Assistant</h1>
          <p>Demo login with dummy credentials to preview the workflow.</p>
        </div>

        <form className={styles.form} onSubmit={submit}>
          <label>
            Email
            <input
              type="email"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder={DUMMY.username}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="•••••••"
              required
            />
          </label>
          <button type="submit">Login</button>
        </form>

        <div className={styles.hint}>
          <p>
            Dummy credentials:
            <br />
            <code>{DUMMY.username}</code>
            <br />
            <code>{DUMMY.password}</code>
          </p>
          {status === "success" && (
            <p className={styles.success}>
              Authenticated. (Wire this to your backend as needed.)
            </p>
          )}
          {status === "error" && (
            <p className={styles.error}>Invalid credentials. Try again.</p>
          )}
        </div>
      </section>
    </main>
  );
}
