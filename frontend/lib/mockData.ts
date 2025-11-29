export interface PatientEncounter {
  id: string;
  patientId: string;
  patientName: string;
  department: string;
  ward: string;
  bedNo: string;
  paymentMethod: string;
  tpaName?: string;
  dischargeOrderedAt: string;
  status: string;
  admissionDate: string;
  lastUpdated: string;
}

export const mockEncounters: PatientEncounter[] = [
  {
    id: "1",
    patientId: "UHID12345",
    patientName: "Rahul Sharma",
    department: "Cardiology",
    ward: "Private",
    bedNo: "3-12",
    paymentMethod: "TPA",
    tpaName: "MediAssist",
    dischargeOrderedAt: "Today 09:20",
    status: "Discharge ordered",
    admissionDate: "2025-11-25",
    lastUpdated: "2025-11-29T09:20:00"
  },
  {
    id: "2",
    patientId: "UHID12346",
    patientName: "Neha Patel",
    department: "General Medicine",
    ward: "Ward 1B",
    bedNo: "5-08",
    paymentMethod: "Cash",
    dischargeOrderedAt: "Today 08:05",
    status: "Preparing sheet",
    admissionDate: "2025-11-28",
    lastUpdated: "2025-11-29T08:05:00"
  },
  {
    id: "3",
    patientId: "UHID12347",
    patientName: "Amit Kumar",
    department: "Neurology",
    ward: "Ward 2A",
    bedNo: "2-15",
    paymentMethod: "Insurance",
    tpaName: "Star Health",
    dischargeOrderedAt: "Today 10:30",
    status: "Discharge ordered",
    admissionDate: "2025-11-26",
    lastUpdated: "2025-11-29T10:30:00"
  }
];

export const mockEncounterDetail = {
  id: 1,
  patientId: "UHID12345",
  patientName: "Rahul Sharma",
  department: "Cardiology",
  ward: "Private",
  bedNo: "3-12",
  diagnosis: "Acute coronary syndrome",
  paymentMethod: "TPA",
  tpaName: "MediAssist",
};

export const mockProcedures =
  "Coronary angiography performed; no critical stenosis. Echocardiography showed preserved EF.";

export const mockMeds =
  "Aspirin 75 mg OD, Clopidogrel 75 mg OD, Atorvastatin 20 mg HS, Pantoprazole 40 mg OD for 14 days.";

export const mockTPAPrediction = "~45 minutes";
