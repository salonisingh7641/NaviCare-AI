"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import styles from "./page.module.css";
import { mockEncounters, type PatientEncounter } from "../../lib/mockData";

export default function DashboardPage() {
  const [encounters, setEncounters] = useState<PatientEncounter[]>(mockEncounters);

  useEffect(() => {
    // TODO: replace with real fetch: GET /api/encounters -> backend
    setEncounters(mockEncounters);
  }, []);

  const router = useRouter();
  
  const handleViewSummary = (id: string) => {
    router.push(`/summary/${id}`);
  };

  return (
    <main className={styles.container}>
      <header className={styles.header}>
        <div>
          <p className={styles.kicker}>NaviCare AI</p>
          <h1 className={styles.pageTitle}>Discharge Summary Dashboard</h1>
          <p className={styles.sub}>
            Powered by Prompt & Prejudice
          </p>
        </div>
        <div className={styles.headerActions}>
          <button 
            className={styles.newSummaryButton}
            onClick={() => router.push('/new-summary')}
          >
            + New Summary
          </button>
          <Link href="/" className={styles.logoutLink}>
            Logout
          </Link>
        </div>
      </header>

      <div className={styles.filters}>
        <div className={styles.filterGroup}>
          <label htmlFor="status-filter">Status:</label>
          <select id="status-filter" className={styles.filterSelect}>
            <option value="all">All</option>
            <option value="pending">Pending</option>
            <option value="in-progress">In Progress</option>
            <option value="completed">Completed</option>
          </select>
        </div>
        <div className={styles.filterGroup}>
          <label htmlFor="department-filter">Department:</label>
          <select id="department-filter" className={styles.filterSelect}>
            <option value="all">All Departments</option>
            <option value="cardiology">Cardiology</option>
            <option value="neurology">Neurology</option>
            <option value="orthopedics">Orthopedics</option>
            <option value="general">General Medicine</option>
          </select>
        </div>
        <div className={styles.searchBox}>
          <input 
            type="text" 
            placeholder="Search patients..." 
            className={styles.searchInput}
          />
        </div>
      </div>

      <section className={styles.list}>
        {encounters.map((enc) => (
          <article key={enc.id} className={styles.card} onClick={() => handleViewSummary(enc.id)}>
            <div className={styles.cardHeader}>
              <div>
                <h3 className={styles.patientName}>{enc.patientName}</h3>
                <p className={styles.patientId}>UHID: {enc.patientId}</p>
              </div>
              <div className={`${styles.statusBubble} ${enc.status.toLowerCase().replace(/\s+/g, '-')}`}>
                {enc.status}
              </div>
            </div>
            
            <div className={styles.cardDetails}>
              <div className={styles.detailItem}>
                <span className={styles.detailLabel}>Department:</span>
                <span className={styles.detailValue}>{enc.department}</span>
              </div>
              <div className={styles.detailItem}>
                <span className={styles.detailLabel}>Admission:</span>
                <span className={styles.detailValue}>{enc.admissionDate || 'N/A'}</span>
              </div>
              <div className={styles.detailItem}>
                <span className={styles.detailLabel}>Payment:</span>
                <span className={styles.detailValue}>
                  {enc.paymentMethod}
                  {enc.tpaName && <span className={styles.tpaBadge}>{enc.tpaName}</span>}
                </span>
              </div>
            </div>
            
              <div className={styles.cardFooter}>
                <div className={styles.footerDetails}>
                  <div>
                    <p className={styles.label}>Discharge ordered</p>
                    <p className={styles.value}>{enc.dischargeOrderedAt}</p>
                  </div>
                  <div>
                    <p className={styles.label}>Bed</p>
                    <p className={styles.value}>
                      {enc.ward} • {enc.bedNo}
                    </p>
                  </div>
                </div>
                <div className={styles.footerActions}>
                  <button 
                    className={styles.viewButton}
                    onClick={(e) => {
                      e.stopPropagation();
                      handleViewSummary(enc.id);
                    }}
                  >
                    View Status
                  </button>
                  <span className={styles.lastUpdated}>
                    Last updated: {enc.lastUpdated || 'Today'}
                  </span>
                </div>
              </div>
          </article>
        ))}
      </section>
    </main>
  );
}
