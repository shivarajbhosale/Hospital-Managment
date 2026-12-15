import { useEffect, useState } from "react";
import api, { errorText } from "../api";
import { useAuth } from "../AuthContext";

const EMPTY = { first_name: "", last_name: "", date_of_birth: "", gender: "M", phone: "", email: "", address: "", blood_group: "" };

export default function Patients() {
  const { user } = useAuth();
  const canEdit = ["ADMIN", "RECEPTIONIST"].includes(user.role);
  const [patients, setPatients] = useState([]);
  const [search, setSearch] = useState("");
  const [form, setForm] = useState(EMPTY);
  const [error, setError] = useState("");

  const load = () => api.get("/patients/", { params: { search } }).then((r) => setPatients(r.data));
  useEffect(() => { load(); }, [search]);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/patients/", form);
      setForm(EMPTY);
      load();
    } catch (err) { setError(errorText(err)); }
  };

  const remove = async (id) => {
    if (!window.confirm("Delete this patient and all their records?")) return;
    await api.delete(`/patients/${id}/`);
    load();
  };

  return (
    <>
      <h1>Patients</h1>
      {canEdit && (
        <form className="card grid" onSubmit={submit}>
          <input placeholder="First name" value={form.first_name} onChange={set("first_name")} required />
          <input placeholder="Last name" value={form.last_name} onChange={set("last_name")} required />
          <input type="date" value={form.date_of_birth} onChange={set("date_of_birth")} required />
          <select value={form.gender} onChange={set("gender")}>
            <option value="M">Male</option><option value="F">Female</option><option value="O">Other</option>
          </select>
          <input placeholder="Phone" value={form.phone} onChange={set("phone")} required />
          <input type="email" placeholder="Email" value={form.email} onChange={set("email")} />
          <input placeholder="Blood group (e.g. O+)" value={form.blood_group} onChange={set("blood_group")} />
          <input placeholder="Address" value={form.address} onChange={set("address")} />
          <button type="submit">Register patient</button>
          {error && <p className="error full">{error}</p>}
        </form>
      )}
      <input className="search" placeholder="Search by name, phone or email..." value={search} onChange={(e) => setSearch(e.target.value)} />
      <table>
        <thead><tr><th>Name</th><th>DOB</th><th>Gender</th><th>Phone</th><th>Blood</th>{canEdit && <th />}</tr></thead>
        <tbody>
          {patients.map((p) => (
            <tr key={p.id}>
              <td>{p.first_name} {p.last_name}</td><td>{p.date_of_birth}</td><td>{p.gender}</td>
              <td>{p.phone}</td><td>{p.blood_group}</td>
              {canEdit && <td><button className="danger" onClick={() => remove(p.id)}>Delete</button></td>}
            </tr>
          ))}
          {!patients.length && <tr><td colSpan="6" className="center">No patients found.</td></tr>}
        </tbody>
      </table>
    </>
  );
}
