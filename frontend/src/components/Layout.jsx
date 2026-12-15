import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

const LINKS = [
  { to: "/", label: "Dashboard", roles: ["ADMIN", "DOCTOR", "RECEPTIONIST"] },
  { to: "/patients", label: "Patients", roles: ["ADMIN", "DOCTOR", "RECEPTIONIST"] },
  { to: "/appointments", label: "Appointments", roles: ["ADMIN", "DOCTOR", "RECEPTIONIST"] },
  { to: "/invoices", label: "Billing", roles: ["ADMIN", "RECEPTIONIST"] },
  { to: "/prescriptions", label: "Prescriptions", roles: ["ADMIN", "DOCTOR"] },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="shell">
      <aside className="sidebar">
        <h2>HMS</h2>
        <nav>
          {LINKS.filter((l) => l.roles.includes(user.role)).map((l) => (
            <NavLink key={l.to} to={l.to} end={l.to === "/"}>{l.label}</NavLink>
          ))}
        </nav>
        <div className="who">
          <div>{user.name}</div>
          <small>{user.role}</small>
          <button onClick={() => { logout(); navigate("/login"); }}>Log out</button>
        </div>
      </aside>
      <main className="content"><Outlet /></main>
    </div>
  );
}
