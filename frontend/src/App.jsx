import { useEffect, useMemo, useState } from "react";

import AgentChat from "./components/AgentChat";
import TaskForm from "./components/TaskForm";
import TaskList from "./components/TaskList";
import {
  createTask,
  deleteTask,
  getTasks,
  sendAgentMessage,
  updateTask,
} from "./api";

function App() {
  const [tasks, setTasks] = useState([]);
  const [apiError, setApiError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [activeFilter, setActiveFilter] = useState("all");

  const taskStats = useMemo(() => {
    return {
      total: tasks.length,
      open: tasks.filter((task) => task.status === "open").length,
      done: tasks.filter((task) => task.status === "done").length,
      highPriority: tasks.filter((task) => task.priority === "high").length,
    };
  }, [tasks]);

  const filteredTasks = useMemo(() => {
    if (activeFilter === "open") {
      return tasks.filter((task) => task.status === "open");
    }

    if (activeFilter === "done") {
      return tasks.filter((task) => task.status === "done");
    }

    if (activeFilter === "high") {
      return tasks.filter((task) => task.priority === "high");
    }

    return tasks;
  }, [tasks, activeFilter]);

  async function loadTasks() {
    try {
      setIsLoading(true);
      setApiError("");
      const data = await getTasks();
      setTasks(data);
    } catch (error) {
      setApiError(error.message || "Could not load tasks.");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleCreateTask(task) {
    await createTask(task);
    await loadTasks();
  }

  async function handleCompleteTask(task) {
    await updateTask(task.id, {
      status: "done",
    });
    await loadTasks();
  }

  async function handleDeleteTask(taskId) {
    await deleteTask(taskId);
    await loadTasks();
  }

  async function handleSendAgentMessage(message) {
    const response = await sendAgentMessage(message);
    await loadTasks();
    return response;
  }

  useEffect(() => {
    loadTasks();
  }, []);

  return (
    <main className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">Backend + Web App + LLM Agent</p>
          <h1>AI Task Assistant</h1>
          <p>
            A simple full-stack project that connects a FastAPI backend,
            SQLite task storage and a Groq-powered AI assistant.
          </p>
        </div>

        <div className="hero-status">
          <span className="status-dot"></span>
          <span>API connected to localhost:8001</span>
        </div>
      </header>

      <section className="stats-grid">
        <article className="stat-card">
          <span>Total</span>
          <strong>{taskStats.total}</strong>
        </article>

        <article className="stat-card">
          <span>Open</span>
          <strong>{taskStats.open}</strong>
        </article>

        <article className="stat-card">
          <span>Done</span>
          <strong>{taskStats.done}</strong>
        </article>

        <article className="stat-card">
          <span>High Priority</span>
          <strong>{taskStats.highPriority}</strong>
        </article>
      </section>

      {apiError && (
        <div className="error-banner">
          {apiError}
        </div>
      )}

      <section className="layout">
        <div className="left-column">
          <TaskForm onCreateTask={handleCreateTask} />
          <AgentChat onSendMessage={handleSendAgentMessage} />
        </div>

        <div className="right-column">
          {isLoading ? (
            <section className="card">
              <h2>Tasks</h2>
              <p className="muted">Loading tasks...</p>
            </section>
          ) : (
            <TaskList
              tasks={filteredTasks}
              totalTasks={tasks.length}
              activeFilter={activeFilter}
              onFilterChange={setActiveFilter}
              onCompleteTask={handleCompleteTask}
              onDeleteTask={handleDeleteTask}
            />
          )}
        </div>
      </section>
    </main>
  );
}

export default App;