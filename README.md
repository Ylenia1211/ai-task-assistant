# AI Task Assistant

AI Task Assistant is a simple full-stack web application that integrates a backend task management service with a web interface and an LLM-powered AI agent.

The project demonstrates how a web application can connect to backend services and use an AI agent to interpret natural language requests, map them to structured backend actions, and safely execute those actions through a FastAPI API.

## Overview

The application allows users to manage tasks manually through a React dashboard or interact with an AI assistant using natural language.

Example user requests:

```text
Create an urgent task to prepare the README by tomorrow
Show me the high priority tasks
Summarize my tasks
Mark task 2 as completed
Change the priority of task 1 to low
```

The AI agent does not write directly to the database. Instead, it converts the user message into a structured backend action. The FastAPI backend validates and executes the action safely.

## Features

* Full-stack task management application
* React frontend built with Vite
* FastAPI backend
* SQLite database with SQLAlchemy
* CRUD operations for tasks
* Groq-powered LLM agent
* Natural language task creation
* Natural language task update and completion
* LLM-generated task summaries
* Task filtering by status and priority
* Dashboard statistics
* Safe backend execution layer
* Environment-based configuration

## Tech Stack

### Frontend

* React
* Vite
* JavaScript
* CSS

### Backend

* Python
* FastAPI
* SQLAlchemy
* SQLite
* Pydantic
* Groq API
* python-dotenv

## Architecture

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Backend
  |
  +--> Task CRUD API
  |
  +--> Agent Endpoint
          |
          v
      Groq LLM
          |
          v
  Structured Backend Action
          |
          v
  Validated Database Operation
          |
          v
       SQLite
```

## Agent Workflow

The AI agent follows a safe execution pattern:

```text
User message
  |
  v
Intent interpretation
  |
  v
Structured JSON action
  |
  v
Backend validation
  |
  v
Database operation
  |
  v
Response to frontend
```

Example:

```text
User: Create an urgent task to prepare the README by tomorrow
```

The LLM maps the request to a structured action:

```json
{
  "action": "create_task",
  "params": {
    "title": "prepare the README",
    "priority": "high",
    "due_date": "tomorrow"
  }
}
```

The backend then validates and executes the action using its own internal functions.

## Project Structure

```text
ai-task-assistant/
│
├── README.md
├── .gitignore
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── agent.py
│   ├── requirements.txt
│   ├── .env.example
│
└── frontend/
    ├── package.json
    ├── index.html
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── api.js
        ├── main.jsx
        ├── styles.css
        └── components/
            ├── AgentChat.jsx
            ├── TaskForm.jsx
            └── TaskList.jsx
```

## Backend API Endpoints

### Health Check

```http
GET /health
```

Returns the backend status.

### Get All Tasks

```http
GET /tasks
```

Returns all saved tasks.

### Create Task

```http
POST /tasks
```

Request body:

```json
{
  "title": "Prepare project README",
  "description": "Write a professional README for GitHub",
  "status": "open",
  "priority": "high",
  "due_date": "tomorrow"
}
```

### Get Task by ID

```http
GET /tasks/{task_id}
```

Returns a single task.

### Update Task

```http
PUT /tasks/{task_id}
```

Request body:

```json
{
  "status": "done"
}
```

### Delete Task

```http
DELETE /tasks/{task_id}
```

Deletes a task.

### Send Message to AI Agent

```http
POST /agent/message
```

Request body:

```json
{
  "message": "Summarize my tasks"
}
```

Example response:

```json
{
  "action": "summarize_tasks",
  "message": "Here is a practical summary of your current tasks...",
  "data": []
}
```

## Environment Variables

Create a `.env` file inside the `backend/` folder.

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
```

An example file is provided:

```text
backend/.env.example
```

Never commit your real `.env` file to GitHub.

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/ai-task-assistant.git
cd ai-task-assistant
```

### 2. Backend Setup

Go to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it.

On macOS or Linux:

```bash
source venv/bin/activate
```

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your `.env` file:

```bash
cp .env.example .env
```

Add your Groq API key to `.env`.

Run the backend:

```bash
uvicorn main:app --reload --port 8001
```

The backend will be available at:

```text
http://127.0.0.1:8001
```

Interactive API documentation:

```text
http://127.0.0.1:8001/docs
```

### 3. Frontend Setup

Open another terminal and go to the frontend folder:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Run the frontend:

```bash
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

## Usage Examples

### Create a Task with the AI Agent

```text
Create an urgent task to prepare the README by tomorrow
```

### List Urgent Tasks

```text
Show me the high priority tasks
```

### Summarize Tasks

```text
Summarize my tasks
```

### Complete a Task

```text
Mark task 2 as completed
```

### Update a Task

```text
Change the priority of task 1 to low
```

## Key Design Decisions

### LLM as an Intent Router

The LLM is used to understand natural language and convert it into structured actions. It does not directly access or modify the database.

### Safe Backend Execution

All database operations are performed by FastAPI functions after validating the LLM output.

### Hybrid Agent Logic

The backend can handle common actions deterministically while using the LLM for more flexible natural language interpretation and summaries.

### Simple Local Persistence

SQLite is used to keep the project lightweight and easy to run locally.

## Future Improvements

* User authentication
* Persistent user accounts
* Task due dates using real datetime values
* Advanced task search
* Docker setup
* Unit and integration tests
* Deployment configuration
* Support for multiple LLM providers
* Agent action logs
* Human confirmation before sensitive actions
* Real-time updates

## Portfolio Value

This project demonstrates:

* Full-stack application development
* REST API design
* Backend service integration
* Database modeling
* LLM API integration
* Prompt engineering
* Safe AI agent execution patterns
* Frontend state management
* Practical AI-assisted productivity workflow

## License

This project is licensed under the MIT License.
