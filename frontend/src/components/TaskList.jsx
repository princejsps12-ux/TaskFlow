import { deleteTask } from "../api/client.js";

function formatDate(value) {
  if (!value) return "—";
  return new Date(value).toLocaleString();
}

export default function TaskList({ tasks, onChanged }) {
  if (!tasks.length) {
    return <p className="empty">No tasks yet. Queue one above to get started.</p>;
  }

  async function handleDelete(id) {
    await deleteTask(id);
    onChanged?.();
  }

  return (
    <ul className="task-list">
      {tasks.map((task) => (
        <li key={task.id} className="task-item">
          <div className="task-main">
            <div className="task-title-row">
              <span className="task-title">{task.title}</span>
              <span className={`badge badge-${task.status}`}>{task.status}</span>
            </div>
            {task.description && <p className="task-desc">{task.description}</p>}
            <div className="task-meta">
              <span className="chip">{task.task_type_display || task.task_type}</span>
              <span>Created {formatDate(task.created_at)}</span>
              {task.completed_at && <span>· Completed {formatDate(task.completed_at)}</span>}
            </div>
            {task.status === "failed" && task.error_message && (
              <p className="task-error">Error: {task.error_message}</p>
            )}
          </div>
          <button
            className="btn btn-danger btn-sm"
            onClick={() => handleDelete(task.id)}
            title="Delete task"
          >
            Delete
          </button>
        </li>
      ))}
    </ul>
  );
}
