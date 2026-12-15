import { useEffect, useState } from "react";
import api from "../api";
import { useAuth } from "../AuthContext";

export default function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState({});
  const today = new Date().toISOString().slice(0, 10);

  useEffect(() => {
    const calls = {
      patients: api.get("/patients/"),
      today: api.get("/appointments/", { params: { date: today, status: "SCHEDULED" } }),
    };
    if (["ADMIN", "RECEPTIONIST"].includes(user.role))
      calls.pending = api.get("/invoices/", { params: { search: "" } });

    Promise.all(Object.entries(calls).map(([k, p]) => p.then((r) => [k, r.data]))).then((res) => {
      const d = Object.fromEntries(res);
      setStats({
        patients: d.patients.length,
        today: d.today.length,
        pending: d.pending ? d.pending.filter((i) => i.status === "PENDING").length : null,
      });
    });
  }, []);

  return (
    <>
      <h1>Welcome, {user.name}</h1>
      <div className="stats">
        <div className="card stat"><span>{stats.patients ?? "-"}</span>Patients</div>
        <div className="card stat"><span>{stats.today ?? "-"}</span>Appointments today</div>
        {stats.pending != null && <div className="card stat"><span>{stats.pending}</span>Pending invoices</div>}
      </div>
    </>
  );
}
