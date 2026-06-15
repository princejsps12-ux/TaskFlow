import { useCallback, useEffect, useRef, useState } from "react";
import { listTasks, getStats, ApiError } from "../api/client.js";
import StatsBar from "./StatsBar.jsx";
import TaskForm from "./TaskForm.jsx";
import TaskList from "./TaskList.jsx";

const STATUS_OPTIONS = ["", "pending", "processing", "completed", "failed"];
const TYPE_OPTIONS = ["", "email", "report", "data_processing"];

export default function Dashboard() {
  const [tasks, setTasks] = useState([]);
  const [stats, setStats] = useState(null);
  const [filters, setFilters] = useState({ status: "", task_type: "" });
  const [error, setError] = useState("");
  const filtersRef = useRef(filters);
  filtersRef.current = filters;

  const refresh = useCallback(async () => {
    try {
      const [taskData, statData] = await Promise.all([
        listTasks(filtersRef.current),
        getStats(),
      ]);
      setTasks(taskData);
      setStats(statData);
      setError("");
    } catch (err) {
      setError(err instanceof ApiError ? err.readable : "Failed to load tasks.");
    }
  }, []);

  // Initial load + refresh whenever filters change.
  useEffect(() => {
    refresh();
  }, [filters, refresh]);

  // Poll every 3s so background status changes appear "live".
  useEffect(() => {
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, [refresh]);

  return (
    <div className="dashboard">
      <StatsBar stats={stats} />

      <div className="dashboard-grid">
        <section className="card">
          <h2>New task</h2>
          <TaskForm onCreated={refresh} />
        </section>

        <section className="card">
          <div className="list-header">
            <h2>Your tasks</h2>
            <div className="filters">
              <select
                value={filters.status}
                onChange={(e) => setFilters((f) => ({ ...f, status: e.target.value }))}
              >
                {STATUS_OPTIONS.map((s) => (
                  <option key={s} value={s}>{s ? s : "All statuses"}</option>
                ))}
              </select>
              <select
                value={filters.task_type}
                onChange={(e) => setFilters((f) => ({ ...f, task_type: e.target.value }))}
              >
                {TYPE_OPTIONS.map((t) => (
                  <option key={t} value={t}>{t ? t.replace("_", " ") : "All types"}</option>
                ))}
              </select>
            </div>
          </div>

          {error && <div className="alert alert-error">{error}</div>}
          <TaskList tasks={tasks} onChanged={refresh} />
        </section>
      </div>
    </div>
  );
}
