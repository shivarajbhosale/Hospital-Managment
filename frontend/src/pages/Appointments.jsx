import { useEffect, useState } from "react";
import api, { errorText } from "../api";
import { useAuth } from "../AuthContext";

export default function Appointments() {
  const { user } = useAuth();
  const [appts, setAppts] = useState([]);
  const [patients, setPatients] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [dateFilter, setDateFilter] = useState("");
  const [form, setForm] = useState({ patient: "", doctor: "", date: "", time: "", reason: "" });
  const [error, setError] = useState("");

  const load = () =>
    api.get("/appointments/", { params: dateFilter ? { date: dateFilter } : {} }).then((r) => setAppts(r.data));

  useEffect(() => {
    api.get("/patients/").then((r) => setPatients(r.data));
    api.get("/doctors/").then((r) => setDoctors(r.data));
  }, []);
  useEffect(() => { load(); }, [dateFilter]);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const book = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/appointments/", form);
      setForm({ patient: "", doctor: "", date: "", time: "", reason: "" });
      load();
    } catch (err) { setError(errorText(err)); }
  };

  const act = async (id, action) => {
    try {
      await api.post(`/appointments/${id}/${action}/`);
      load();
    } catch (err) { setError(errorText(err)); }
  };

  return (
    <>
      <h1>Appointments</h1>
      <form className="card grid" onSubmit={book}>
        <select value={form.patient} onChange={set("patient")} required>
          <option value="">Select patient</option>
          {patients.map((p) => <option key={p.id} value={p.id}>{p.first_name} {p.last_name}</option>)}
        </select>
        <select value={form.doctor} onChange={set("doctor")} required>
          <option value="">Select doctor</option>
          {doctors.map((d) => <option key={d.id} value={d.id}>Dr. {d.name} - {d.specialization}</option>)}
        </select>
        <input type="date" value={form.date} onChange={set("date")} required />
        <input type="time" value={form.time} onChange={set("time")} required />
        <input placeholder="Reason for visit" value={form.reason} onChange={set("reason")} />
        <button type="submit">Book appointment</button>
        {error && <p className="error full">{error}</p>}
      </form>

      <label className="filter">Filter by date: <input type="date" value={dateFilter} onChange={(e) => setDateFilter(e.target.value)} />
        {dateFilter && <button onClick={() => setDateFilter("")}>Clear</button>}
      </label>

      <table>
        <thead><tr><th>Date</th><th>Time</th><th>Patient</th><th>Doctor</th><th>Reason</th><th>Status</th><th /></tr></thead>
        <tbody>
          {appts.map((a) => (
            <tr key={a.id}>
              <td>{a.date}</td><td>{a.time.slice(0, 5)}</td><td>{a.patient_name}</td><td>{a.doctor_name}</td>
              <td>{a.reason}</td><td><span className={`badge ${a.status}`}>{a.status}</span></td>
              <td>
                {a.status === "SCHEDULED" && (
                  <>
                    <button onClick={() => act(a.id, "complete")}>Complete</button>{" "}
                    <button className="danger" onClick={() => act(a.id, "cancel")}>Cancel</button>
                  </>
                )}
              </td>
            </tr>
          ))}
          {!appts.length && <tr><td colSpan="7" className="center">No appointments.</td></tr>}
        </tbody>
      </table>
    </>
  );
}
