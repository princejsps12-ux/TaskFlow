const CARDS = [
  { key: "total", label: "Total" },
  { key: "pending", label: "Pending" },
  { key: "processing", label: "Processing" },
  { key: "completed", label: "Completed" },
  { key: "failed", label: "Failed" },
];

export default function StatsBar({ stats }) {
  return (
    <div className="stats-bar">
      {CARDS.map((card) => (
        <div key={card.key} className={`stat-card stat-${card.key}`}>
          <span className="stat-value">{stats ? stats[card.key] : "—"}</span>
          <span className="stat-label">{card.label}</span>
        </div>
      ))}
    </div>
  );
}
