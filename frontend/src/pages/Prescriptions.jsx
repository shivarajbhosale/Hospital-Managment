import { useEffect, useState } from "react";
import api, { downloadPdf, errorText } from "../api";
import { useAuth } from "../AuthContext";

const blankItem = { medicine: "", dosage: "", frequency: "", duration_days: 5 };

export default function Prescriptions() {
  const { user } = useAuth();
  const isDoctor = user.role === "DOCTOR";
  const [list, setList] = useState([]);
  const [patients, setPatients] = useState([]);
  const [form, setForm] = useState({ patient: "", diagnosis: "", notes: "" });
  const [items, setItems] = useState([{ ...blankItem }]);
  const [error, setError] = useState("");

  const load = () => api.get("/prescriptions/").then((r) => setList(r.data));
  useEffect(() => {
    load();
    api.get("/patients/").then((r) => setPatients(r.data));
  }, []);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });
  const setItem = (idx, k, v) => setItems(items.map((it, i) => (i === idx ? { ...it, [k]: v } : it)));

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/prescriptions/", { ...form, items });
      setForm({ patient: "", diagnosis: "", notes: "" });
      setItems([{ ...blankItem }]);
      load();
    } catch (err) { setError(errorText(err)); }
  };

  return (
    <>
      <h1>Prescriptions</h1>
      {isDoctor && (
        <form className="card" onSubmit={submit}>
          <div className="grid">
            <select value={form.patient} onChange={set("patient")} required>
              <option value="">Select patient</option>
              {patients.map((p) => <option key={p.id} value={p.id}>{p.first_name} {p.last_name}</option>)}
            </select>
            <input placeholder="Diagnosis" value={form.diagnosis} onChange={set("diagnosis")} required />
            <input placeholder="Notes / advice" value={form.notes} onChange={set("notes")} />
          </div>
          <h3>Medicines</h3>
          {items.map((it, idx) => (
            <div className="grid item-row" key={idx}>
              <input placeholder="Medicine" value={it.medicine} onChange={(e) => setItem(idx, "medicine", e.target.value)} required />
              <input placeholder="Dosage (500 mg)" value={it.dosage} onChange={(e) => setItem(idx, "dosage", e.target.value)} required />
              <input placeholder="Frequency (twice a day)" value={it.frequency} onChange={(e) => setItem(idx, "frequency", e.target.value)} required />
              <input type="number" min="1" placeholder="Days" value={it.duration_days} onChange={(e) => setItem(idx, "duration_days", e.target.value)} required />
              {items.length > 1 && <button type="button" className="danger" onClick={() => setItems(items.filter((_, i) => i !== idx))}>Remove</button>}
            </div>
          ))}
          <button type="button" onClick={() => setItems([...items, { ...blankItem }])}>+ Add medicine</button>{" "}
          <button type="submit">Save prescription</button>
          {error && <p className="error">{error}</p>}
        </form>
      )}

      {list.map((rx) => (
        <div className="card" key={rx.id}>
          <strong>{rx.patient_name}</strong> - {rx.doctor_name} <small>({new Date(rx.created_at).toLocaleDateString()})</small>
          <p>Diagnosis: {rx.diagnosis}</p>
          <ul>
            {rx.items.map((i) => <li key={i.id}>{i.medicine} {i.dosage}, {i.frequency}, {i.duration_days} days</li>)}
          </ul>
          {rx.notes && <p><em>{rx.notes}</em></p>}
          <button onClick={() => downloadPdf(`/prescriptions/${rx.id}/pdf/`, `prescription-${rx.id}.pdf`)}>Download PDF</button>
        </div>
      ))}
      {!list.length && <p className="center">No prescriptions yet.</p>}
    </>
  );
}
