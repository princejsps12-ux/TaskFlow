import { useState } from "react";
import { isAuthenticated, logout } from "./api/client.js";
import AuthPage from "./components/AuthPage.jsx";
import Dashboard from "./components/Dashboard.jsx";

export default function App() {
  const [authed, setAuthed] = useState(isAuthenticated());

  function handleLogout() {
    logout();
    setAuthed(false);
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="brand">
          <span className="logo">⚡</span>
          <div>
            <h1>TaskFlow</h1>
            <p className="tagline">Smart Task Queue</p>
          </div>
        </div>
        {authed && (
          <button className="btn btn-ghost" onClick={handleLogout}>
            Log out
          </button>
        )}
      </header>

      <main className="app-main">
        {authed ? (
          <Dashboard />
        ) : (
          <AuthPage onAuthenticated={() => setAuthed(true)} />
        )}
      </main>

      <footer className="app-footer">
        <span>TaskFlow · Django + DRF + Celery + React</span>
      </footer>
    </div>
  );
}
