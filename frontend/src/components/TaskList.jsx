const filters = [
  {
    label: "All",
    value: "all",
  },
  {
    label: "Open",
    value: "open",
  },
  {
    label: "Done",
    value: "done",
  },
  {
    label: "High priority",
    value: "high",
  },
];

function TaskFilters({ activeFilter, onFilterChange }) {
  return (
    <div className="task-filters">
      {filters.map((filter) => (
        <button
          key={filter.value}
          type="button"
          className={activeFilter === filter.value ? "filter active" : "filter"}
          onClick={() => onFilterChange(filter.value)}
        >
          {filter.label}
        </button>
      ))}
    </div>
  );
}

function TaskList({
  tasks,
  totalTasks,
  activeFilter,
  onFilterChange,
  onCompleteTask,
  onDeleteTask,
}) {
  return (
    <section className="card">
      <div className="section-header">
        <div>
          <h2>Tasks</h2>
          <p className="muted small">
            Showing {tasks.length} of {totalTasks} tasks
          </p>
        </div>

        <span className="badge">{tasks.length}</span>
      </div>

      <TaskFilters
        activeFilter={activeFilter}
        onFilterChange={onFilterChange}
      />

      {tasks.length === 0 ? (
        <p className="muted">
          No tasks match this filter. Create one manually or ask the AI assistant.
        </p>
      ) : (
        <div className="task-list">
          {tasks.map((task) => (
            <article key={task.id} className={`task-item ${task.status}`}>
              <div>
                <h3>{task.title}</h3>

                <div className="task-meta">
                  <span>Status: {task.status}</span>
                  <span>Priority: {task.priority}</span>
                  {task.due_date && <span>Due: {task.due_date}</span>}
                </div>

                {task.description && (
                  <p className="task-description">{task.description}</p>
                )}
              </div>

              <div className="task-actions">
                {task.status !== "done" && (
                  <button
                    type="button"
                    className="secondary"
                    onClick={() => onCompleteTask(task)}
                  >
                    Complete
                  </button>
                )}

                <button
                  type="button"
                  className="danger"
                  onClick={() => onDeleteTask(task.id)}
                >
                  Delete
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

export default TaskList;