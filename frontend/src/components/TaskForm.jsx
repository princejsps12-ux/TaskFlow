import { useState } from "react";
import { createTask, ApiError } from "../api/client.js";

const TASK_TYPES = [
  { value: "email", label: "Email" },
  { value: "report", label: "Report" },
  { value: "data_processing", label: "Data Processing" },
];

export default function TaskForm({ onCreated }) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [taskType, setTaskType] = useState("email");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      await createTask({ title, description, task_type: taskType });
      setTitle("");
      setDescription("");
      setTaskType("email");
      onCreated?.();
    } catch (err) {
      setError(err instanceof ApiError ? err.readable : "Could not create task.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="form">
      <label>
        Title
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="e.g. Generate monthly report"
          required
          maxLength={255}
        />
      </label>
      <label>
        Description
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Optional details…"
          rows={2}
        />
      </label>
      <label>
        Type
        <select value={taskType} onChange={(e) => setTaskType(e.target.value)}>
          {TASK_TYPES.map((t) => (
            <option key={t.value} value={t.value}>{t.label}</option>
          ))}
        </select>
      </label>

      {error && <div className="alert alert-error">{error}</div>}

      <button className="btn btn-primary" type="submit" disabled={busy}>
        {busy ? "Queuing…" : "Queue task"}
      </button>
    </form>
  );
}
