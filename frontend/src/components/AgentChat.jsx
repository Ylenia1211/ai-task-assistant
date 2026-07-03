import { useState } from "react";

function AgentChat({ onSendMessage }) {
  const [message, setMessage] = useState("");
  const [chatLog, setChatLog] = useState([]);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    const cleanMessage = message.trim();

    if (!cleanMessage) {
      return;
    }

    setChatLog((currentLog) => [
      ...currentLog,
      {
        role: "user",
        text: cleanMessage,
      },
    ]);

    setMessage("");
    setIsLoading(true);

    try {
      const response = await onSendMessage(cleanMessage);

      setChatLog((currentLog) => [
        ...currentLog,
        {
          role: "assistant",
          text: response.message,
          action: response.action,
        },
      ]);
    } catch (error) {
      setChatLog((currentLog) => [
        ...currentLog,
        {
          role: "assistant",
          text: error.message || "Something went wrong.",
          action: "error",
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <section className="card agent-card">
      <h2>AI Agent</h2>
      <p className="muted">
        Ask the agent to create, update, summarize, list or complete tasks.
      </p>

      <div className="chat-examples">
        <span>Try:</span>
        <code>Crea una task urgente per preparare il README entro domani</code>
        <code>Mostrami le task urgenti</code>
        <code>Riassumi le mie task</code>
      </div>

      <div className="chat-log">
        {chatLog.length === 0 && (
          <p className="muted">No messages yet.</p>
        )}

        {chatLog.map((entry, index) => (
          <div key={index} className={`chat-message ${entry.role}`}>
            <p>{entry.text}</p>
            {entry.action && <span>{entry.action}</span>}
          </div>
        ))}

        {isLoading && (
          <div className="chat-message assistant">
            <p>Thinking...</p>
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask the agent..."
          value={message}
          onChange={(event) => setMessage(event.target.value)}
        />
        <button type="submit" disabled={isLoading}>
          Send
        </button>
      </form>
    </section>
  );
}

export default AgentChat;