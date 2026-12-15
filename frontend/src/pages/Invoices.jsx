import { useEffect, useState } from "react";
import api, { downloadPdf, errorText } from "../api";

export default function Invoices() {
  const [invoices, setInvoices] = useState([]);
  const [patients, setPatients] = useState([]);
  const [form, setForm] = useState({ patient: "", description: "", amount: "" });
  const [error, setError] = useState("");

  const load = () => api.get("/invoices/").then((r) => setInvoices(r.data));
  useEffect(() => {
    load();
    api.get("/patients/").then((r) => setPatients(r.data));
  }, []);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const create = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/invoices/", form);
      setForm({ patient: "", description: "", amount: "" });
      load();
    } catch (err) { setError(errorText(err)); }
  };

  const act = async (id, action) => {
    try { await api.post(`/invoices/${id}/${action}/`); load(); }
    catch (err) { setError(errorText(err)); }
  };

  return (
    <>
      <h1>Billing</h1>
      <form className="card grid" onSubmit={create}>
        <select value={form.patient} onChange={set("patient")} required>
          <option value="">Select patient</option>
          {patients.map((p) => <option key={p.id} value={p.id}>{p.first_name} {p.last_name}</option>)}
        </select>
        <input placeholder="Description (e.g. Consultation)" value={form.description} onChange={set("description")} required />
        <input type="number" step="0.01" min="0" placeholder="Amount (INR)" value={form.amount} onChange={set("amount")} required />
        <button type="submit">Create invoice</button>
        {error && <p className="error full">{error}</p>}
      </form>

      <table>
        <thead><tr><th>#</th><th>Patient</th><th>Description</th><th>Amount</th><th>Status</th><th /></tr></thead>
        <tbody>
          {invoices.map((i) => (
            <tr key={i.id}>
              <td>{i.id}</td><td>{i.patient_name}</td><td>{i.description}</td>
              <td>₹{Number(i.amount).toFixed(2)}</td>
              <td><span className={`badge ${i.status}`}>{i.status}</span></td>
              <td>
                <button onClick={() => downloadPdf(`/invoices/${i.id}/pdf/`, `invoice-${i.id}.pdf`)}>PDF</button>{" "}
                {i.status === "PENDING" && (
                  <>
                    <button onClick={() => act(i.id, "pay")}>Mark paid</button>{" "}
                    <button className="danger" onClick={() => act(i.id, "cancel")}>Cancel</button>
                  </>
                )}
              </td>
            </tr>
          ))}
          {!invoices.length && <tr><td colSpan="6" className="center">No invoices.</td></tr>}
        </tbody>
      </table>
    </>
  );
}
