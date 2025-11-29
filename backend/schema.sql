---------------------------------------------------------
-- 1.1 PATIENTS
---------------------------------------------------------
CREATE TABLE patients (
    id SERIAL PRIMARY KEY,
    hospital_id VARCHAR(50) NOT NULL,
    patient_id VARCHAR(100) UNIQUE NOT NULL,  -- UHID/MRN
    full_name VARCHAR(200) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR(10),
    phone_number VARCHAR(20),
    address_text TEXT,
    has_insurance BOOLEAN,
    insurance_policy_id VARCHAR(20),
    insurance_policy_provider VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

---------------------------------------------------------
-- 1.2 ENCOUNTERS
---------------------------------------------------------
CREATE TABLE encounters (
    encounter_id SERIAL PRIMARY KEY,
    patient_id VARCHAR(100) NOT NULL REFERENCES patients(patient_id),
    encounter_number VARCHAR(100) NOT NULL,
    admission_datetime TIMESTAMPTZ NOT NULL,
    discharge_order_datetime TIMESTAMPTZ,
    discharge_datetime TIMESTAMPTZ,
    department VARCHAR(100),
    ward VARCHAR(100),
    bed_no VARCHAR(50),
    attendant_id INTEGER REFERENCES roles(attendant_id),
    admission_type VARCHAR(50),
    status VARCHAR(30) DEFAULT 'active',
    is_surgery_done BOOLEAN,
    surgery_type VARCHAR(50),
    diagnosis VARCHAR(200),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

---------------------------------------------------------
-- 1.3 CLINICAL NOTES
---------------------------------------------------------
CREATE TABLE clinical_notes (
    clinical_notes_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    note_type VARCHAR(50),
    attendant_id INTEGER REFERENCES roles(attendant_id),
    note_text TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

---------------------------------------------------------
-- 1.3 VITAL SIGNS
---------------------------------------------------------
CREATE TABLE vital_signs (
    vital_signs_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    recorded_at TIMESTAMPTZ NOT NULL,
    attendant_id INTEGER REFERENCES roles(attendant_id),
    temp_c NUMERIC(4,1),
    bp_systolic INTEGER,
    bp_diastolic INTEGER,
    heart_rate INTEGER,
    respiratory_rate INTEGER,
    spo2 NUMERIC(4,1),
    notes TEXT
);

---------------------------------------------------------
-- 1.3 MEDICATIONS
---------------------------------------------------------
CREATE TABLE medications (
    medication_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    medicine_name VARCHAR(200) NOT NULL,
    dose VARCHAR(100),
    route VARCHAR(50),
    frequency VARCHAR(100),
    start_datetime TIMESTAMPTZ,
    end_datetime TIMESTAMPTZ,
    is_discharge_med BOOLEAN DEFAULT FALSE,
    discharge_med_instructions TEXT,
    attendant_id INTEGER REFERENCES roles(attendant_id)
);

---------------------------------------------------------
-- 1.3 LAB RESULTS
---------------------------------------------------------
CREATE TABLE lab_results (
    lab_results_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    test_name VARCHAR(200) NOT NULL,
    result_value VARCHAR(100),
    unit VARCHAR(50),
    is_abnormal BOOLEAN,
    result_datetime TIMESTAMPTZ,
    status VARCHAR(30)
);

---------------------------------------------------------
-- 1.3 RADIOLOGY REPORTS
---------------------------------------------------------
CREATE TABLE radiology_reports (
    radiology_reports_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    modality VARCHAR(50),
    report_text TEXT,
    report_datetime TIMESTAMPTZ,
    attendant_id INTEGER REFERENCES roles(attendant_id),
    is_abnormal BOOLEAN
);

---------------------------------------------------------
-- 1.3 PROCEDURES
---------------------------------------------------------
CREATE TABLE procedures (
    procedure_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    procedure_name VARCHAR(200) NOT NULL,
    procedure_date DATE,
    attendant_id INTEGER REFERENCES roles(attendant_id),
    anesthesia_type VARCHAR(100),
    findings TEXT,
    duration_hrs NUMERIC(5,2),
    procedure_text TEXT
);

---------------------------------------------------------
-- 1.4 BILLS
---------------------------------------------------------
CREATE TABLE bills (
    bill_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    bill_number VARCHAR(100) UNIQUE,
    gross_amount_inr NUMERIC(12,2),
    discounts_inr NUMERIC(12,2),
    net_amount_inr NUMERIC(12,2),
    payment_method VARCHAR(20),
    tpa_name VARCHAR(200),
    status VARCHAR(30) DEFAULT 'draft',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

---------------------------------------------------------
-- BILL LINE ITEMS
---------------------------------------------------------
CREATE TABLE bill_line_items (
    id SERIAL PRIMARY KEY,
    bill_id INTEGER NOT NULL REFERENCES bills(bill_id),
    code VARCHAR(50),
    description VARCHAR(255),
    quantity NUMERIC(10,2),
    unit_price_inr NUMERIC(12,2),
    amount_inr NUMERIC(12,2)
);

---------------------------------------------------------
-- PAYMENTS
---------------------------------------------------------
CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    bill_id INTEGER NOT NULL REFERENCES bills(bill_id),
    payment_type VARCHAR(30),
    amount_inr NUMERIC(12,2),
    status VARCHAR(30),
    paid_at TIMESTAMPTZ,
    transaction_ref VARCHAR(100)
);

---------------------------------------------------------
-- 1.5 INSURANCE POLICY
---------------------------------------------------------
CREATE TABLE insurance_policy (
    insurance_policy_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    insurance_policy_provider VARCHAR(200),
    claim_number VARCHAR(100),
    status VARCHAR(30),
    submitted_at TIMESTAMPTZ,
    approved_at TIMESTAMPTZ,
    rejected_at TIMESTAMPTZ,
    approved_amount_inr NUMERIC(12,2),
    remarks TEXT
);

---------------------------------------------------------
-- 1.6 DISCHARGES
---------------------------------------------------------
CREATE TABLE discharges (
    discharge_id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    discharge_ordered_by INTEGER REFERENCES roles(attendant_id),
    discharge_processed_by INTEGER REFERENCES roles(attendant_id),
    discharge_notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

---------------------------------------------------------
-- 1.7 DISCHARGE REQUESTS (optional workflow table)
---------------------------------------------------------
CREATE TABLE discharge_requests (
    id SERIAL PRIMARY KEY,
    encounter_id INTEGER NOT NULL REFERENCES encounters(encounter_id),
    final_diagnosis_text TEXT,
    procedures_summary_text TEXT,
    discharge_meds_text TEXT,
    payment_method VARCHAR(50),
    tpa_name VARCHAR(200),
    documentation_minutes INTEGER,
    tpa_clearance_minutes INTEGER,
    total_tat_minutes INTEGER,
    expected_ready_datetime TIMESTAMPTZ,
    reminder_datetime TIMESTAMPTZ,
    status VARCHAR(30),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

---------------------------------------------------------
-- 1.8 DISCHARGE SUMMARIES (generated output storage)
---------------------------------------------------------
CREATE TABLE discharge_summaries (
    id SERIAL PRIMARY KEY,
    discharge_request_id INTEGER REFERENCES discharge_requests(id),
    summary_json JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
