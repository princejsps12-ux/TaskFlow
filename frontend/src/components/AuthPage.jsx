import { useState } from "react";
import { login, signup, ApiError } from "../api/client.js";

export default function AuthPage({ onAuthenticated }) {
  const [mode, setMode] = useState("login"); // "login" | "signup"
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const isLogin = mode === "login";

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (isLogin) await login(email, password);
      else await signup(email, password);
      onAuthenticated();
    } catch (err) {
      setError(err instanceof ApiError ? err.readable : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-card card">
      <div className="tabs">
        <button
          className={`tab ${isLogin ? "active" : ""}`}
          onClick={() => { setMode("login"); setError(""); }}
        >
          Log in
        </button>
        <button
          className={`tab ${!isLogin ? "active" : ""}`}
          onClick={() => { setMode("signup"); setError(""); }}
        >
          Sign up
        </button>
      </div>

      <form onSubmit={handleSubmit} className="form">
        <label>
          Email
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@example.com"
            required
            autoComplete="email"
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder={isLogin ? "Your password" : "At least 8 characters"}
            required
            minLength={isLogin ? undefined : 8}
            autoComplete={isLogin ? "current-password" : "new-password"}
          />
        </label>

        {error && <div className="alert alert-error">{error}</div>}

        <button className="btn btn-primary" type="submit" disabled={busy}>
          {busy ? "Please wait…" : isLogin ? "Log in" : "Create account"}
        </button>
      </form>
    </div>
  );
}
