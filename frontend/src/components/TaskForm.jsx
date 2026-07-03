import { useState } from "react";

function TaskForm({ onCreateTask }) {
  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState("medium");
  const [dueDate, setDueDate] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();

    if (!title.trim()) {
      return;
    }

    await onCreateTask({
      title: title.trim(),
      description: "Created from web form",
      status: "open",
      priority,
      due_date: dueDate || null,
    });

    setTitle("");
    setPriority("medium");
    setDueDate("");
  }

  return (
    <form className="card task-form" onSubmit={handleSubmit}>
      <h2>Create Task</h2>

      <label>
        Title
        <input
          type="text"
          placeholder="Example: Prepare project README"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
        />
      </label>

      <div className="form-row">
        <label>
          Priority
          <select
            value={priority}
            onChange={(event) => setPriority(event.target.value)}
          >
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </label>

        <label>
          Due date
          <select
            value={dueDate}
            onChange={(event) => setDueDate(event.target.value)}
          >
            <option value="">None</option>
            <option value="today">Today</option>
            <option value="tomorrow">Tomorrow</option>
            <option value="this week">This week</option>
            <option value="next week">Next week</option>
          </select>
        </label>
      </div>

      <button type="submit">Add task</button>
    </form>
  );
}

export default TaskForm;