import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function Layout() {
  const { user, logout } = useAuth();
  return (
    <div className="shell">
      <header className="topbar">
        <Link to="/" className="brand">
          SurfacePath
        </Link>
        <nav className="nav">
          <NavLink to="/" end>
            Dashboard
          </NavLink>
          <NavLink to="/scans/new">New scan</NavLink>
          <NavLink to="/history">History</NavLink>
        </nav>
        <div className="user-slot">
          <span className="muted">{user?.username}</span>
          <button type="button" className="btn ghost" onClick={logout}>
            Log out
          </button>
        </div>
      </header>
      <main className="content">
        <Outlet />
      </main>
      <footer className="footer muted">
        Discovery ≠ vulnerability. Graph path ≠ exploit. Authorized use only.
      </footer>
    </div>
  );
}
