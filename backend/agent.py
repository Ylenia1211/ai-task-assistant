import json
import os
import re
from typing import Any, Optional

from dotenv import load_dotenv
from groq import Groq
from sqlalchemy.orm import Session

from models import Task

load_dotenv()

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
)


def serialize_task(task: Task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "due_date": task.due_date,
    }


def extract_task_id(message: str):
    match = re.search(r"\btask\s+(\d+)\b", message.lower())

    if match:
        return int(match.group(1))

    match = re.search(r"\b#(\d+)\b", message.lower())

    if match:
        return int(match.group(1))

    return None


def list_tasks(
    db: Session,
    status: Optional[str] = None,
    priority: Optional[str] = None,
):
    query = db.query(Task)

    if status:
        query = query.filter(Task.status == status)

    if priority:
        query = query.filter(Task.priority == priority)

    tasks = query.order_by(Task.id.desc()).all()

    if not tasks:
        return {
            "action": "list_tasks",
            "message": "Non ho trovato task con questi criteri.",
            "data": [],
        }

    return {
        "action": "list_tasks",
        "message": f"Ho trovato {len(tasks)} task.",
        "data": [serialize_task(task) for task in tasks],
    }


def create_task(
    db: Session,
    title: str,
    description: Optional[str] = None,
    priority: str = "medium",
    due_date: Optional[str] = None,
):
    task = Task(
        title=title,
        description=description or "Created by Groq LLM assistant",
        status="open",
        priority=priority,
        due_date=due_date,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    due_date_text = f" con scadenza {due_date}" if due_date else ""

    return {
        "action": "create_task",
        "message": f"Ho creato la task: {task.title}{due_date_text}. Priorità: {task.priority}.",
        "data": serialize_task(task),
    }


def complete_task(db: Session, task_id: int):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        return {
            "action": "complete_task",
            "message": f"Non ho trovato nessuna task con id {task_id}.",
            "data": None,
        }

    task.status = "done"

    db.commit()
    db.refresh(task)

    return {
        "action": "complete_task",
        "message": f"Ho segnato come completata la task #{task.id}: {task.title}",
        "data": serialize_task(task),
    }


def update_task(
    db: Session,
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str] = None,
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        return {
            "action": "update_task",
            "message": f"Non ho trovato nessuna task con id {task_id}.",
            "data": None,
        }

    if title is not None:
        task.title = title

    if description is not None:
        task.description = description

    if status is not None:
        task.status = status

    if priority is not None:
        task.priority = priority

    if due_date is not None:
        task.due_date = due_date

    db.commit()
    db.refresh(task)

    return {
        "action": "update_task",
        "message": f"Ho aggiornato la task #{task.id}: {task.title}",
        "data": serialize_task(task),
    }


def summarize_tasks(db: Session):
    tasks = db.query(Task).all()

    total = len(tasks)
    open_tasks = len([task for task in tasks if task.status == "open"])
    in_progress_tasks = len([task for task in tasks if task.status == "in_progress"])
    done_tasks = len([task for task in tasks if task.status == "done"])
    high_priority_tasks = len([task for task in tasks if task.priority == "high"])
    medium_priority_tasks = len([task for task in tasks if task.priority == "medium"])
    low_priority_tasks = len([task for task in tasks if task.priority == "low"])

    return {
        "action": "summarize_tasks",
        "message": (
            f"Hai {total} task totali: "
            f"{open_tasks} aperte, "
            f"{in_progress_tasks} in corso, "
            f"{done_tasks} completate. "
            f"Priorità: {high_priority_tasks} alte, "
            f"{medium_priority_tasks} medie, "
            f"{low_priority_tasks} basse."
        ),
        "data": {
            "total": total,
            "open": open_tasks,
            "in_progress": in_progress_tasks,
            "done": done_tasks,
            "high_priority": high_priority_tasks,
            "medium_priority": medium_priority_tasks,
            "low_priority": low_priority_tasks,
        },
    }


def summarize_tasks_with_llm(db: Session):
    tasks = db.query(Task).order_by(Task.id.desc()).all()

    if not tasks:
        return {
            "action": "summarize_tasks",
            "message": "Non hai task salvate al momento.",
            "data": [],
        }

    serialized_tasks = [serialize_task(task) for task in tasks]

    prompt = f"""
Sei un assistente AI per la produttività personale.

Devi leggere la lista di task dell'utente e creare un riepilogo operativo in italiano.

Non limitarti a contare le task.
Devi aiutare l'utente a capire cosa deve fare.

Regole:
- Scrivi in italiano.
- Usa un tono chiaro e pratico.
- Dai priorità a task aperte, task ad alta priorità e task con scadenza oggi o domani.
- Ignora o cita brevemente le task già completate.
- Se ci sono task urgenti, mettile all'inizio.
- Se ci sono troppe task, raggruppale per priorità.
- Non inventare task che non esistono.
- Restituisci massimo 5 punti.
- Ogni punto deve essere breve.
- Concludi con una raccomandazione finale di una frase.

Task attuali:
{json.dumps(serialized_tasks, ensure_ascii=False)}
""".strip()

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Sei un assistente di produttività. "
                        "Genera riepiloghi operativi brevi, chiari e utili."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.3,
        )

        summary = response.choices[0].message.content

        return {
            "action": "summarize_tasks",
            "message": summary,
            "data": serialized_tasks,
        }

    except Exception as error:
        print(f"Groq summary error: {error}")
        return summarize_tasks(db)

def recommend_tasks(db: Session):
    tasks = (
        db.query(Task)
        .filter(Task.status != "done")
        .order_by(Task.id.desc())
        .all()
    )

    if not tasks:
        return {
            "action": "recommend_tasks",
            "message": "Non hai task aperte. Ottimo lavoro.",
            "data": [],
        }

    today_tasks = [task for task in tasks if task.due_date == "today"]
    high_priority_tasks = [task for task in tasks if task.priority == "high"]

    if today_tasks:
        selected_tasks = today_tasks
        message = "Ti consiglio di iniziare dalle task con scadenza oggi."
    elif high_priority_tasks:
        selected_tasks = high_priority_tasks
        message = "Ti consiglio di iniziare dalle task ad alta priorità."
    else:
        selected_tasks = tasks[:3]
        message = "Ti consiglio di iniziare da queste task."

    return {
        "action": "recommend_tasks",
        "message": message,
        "data": [serialize_task(task) for task in selected_tasks],
    }


def get_current_tasks_context(db: Session):
    tasks = db.query(Task).order_by(Task.id.desc()).limit(20).all()
    return [serialize_task(task) for task in tasks]


def build_agent_prompt(user_message: str, db: Session):
    current_tasks = get_current_tasks_context(db)

    return f"""
You are an AI task assistant inside a simple task management web app.

Convert the user's natural language message into exactly one backend action.

You must respond ONLY with valid JSON.
No markdown.
No explanations outside JSON.

Available actions:

create_task:
params:
- title: string
- description: string or null
- priority: "low", "medium", "high"
- due_date: "today", "tomorrow", "this week", "next week", null

list_tasks:
params:
- status: "open", "in_progress", "done", null
- priority: "low", "medium", "high", null

complete_task:
params:
- task_id: number

update_task:
params:
- task_id: number
- title: string or null
- description: string or null
- status: "open", "in_progress", "done", null
- priority: "low", "medium", "high", null
- due_date: "today", "tomorrow", "this week", "next week", null

summarize_tasks:
params: {{}}

recommend_tasks:
params: {{}}

fallback:
params: {{}}

Rules:
- If the user says "urgente", "importante", or "alta priorità", use priority "high".
- If the user says "bassa priorità" or "non urgente", use priority "low".
- If the user says "oggi", use due_date "today".
- If the user says "domani", use due_date "tomorrow".
- If the user asks "cosa devo fare oggi" or "da dove inizio", use recommend_tasks.
- If the user asks to complete a task, extract the task id from expressions like "task 2" or "#2".
- If the user asks to show urgent tasks, use list_tasks with priority "high".
- If the user asks to show open tasks, use list_tasks with status "open".
- If the user asks to show completed tasks, use list_tasks with status "done".

Current tasks:
{json.dumps(current_tasks, ensure_ascii=False)}

User message:
{user_message}

Return this exact JSON shape:
{{
  "action": "create_task",
  "params": {{}},
  "assistant_message": "breve risposta in italiano"
}}
""".strip()


def parse_llm_json(raw_text: str):
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        json_match = re.search(r"\{.*\}", raw_text, re.DOTALL)

        if json_match:
            return json.loads(json_match.group(0))

        raise ValueError("The LLM did not return valid JSON.")


def call_groq_agent(user_message: str, db: Session):
    prompt = build_agent_prompt(user_message, db)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a backend action router. "
                    "Return only valid JSON. No markdown."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    raw_text = response.choices[0].message.content
    return parse_llm_json(raw_text)


def execute_llm_action(llm_result: dict[str, Any], db: Session):
    action = llm_result.get("action", "fallback")
    params = llm_result.get("params", {}) or {}

    if action == "create_task":
        title = params.get("title")

        if not title:
            return {
                "action": "fallback",
                "message": "Non ho capito il titolo della task da creare.",
                "data": None,
            }

        return create_task(
            db=db,
            title=title,
            description=params.get("description"),
            priority=params.get("priority") or "medium",
            due_date=params.get("due_date"),
        )

    if action == "list_tasks":
        return list_tasks(
            db=db,
            status=params.get("status"),
            priority=params.get("priority"),
        )

    if action == "complete_task":
        task_id = params.get("task_id")

        if task_id is None:
            task_id = extract_task_id(llm_result.get("assistant_message", ""))

        if task_id is None:
            return {
                "action": "complete_task",
                "message": "Dimmi quale task vuoi completare. Esempio: 'completa task 3'.",
                "data": None,
            }

        return complete_task(db=db, task_id=int(task_id))

    if action == "update_task":
        task_id = params.get("task_id")

        if task_id is None:
            return {
                "action": "update_task",
                "message": "Dimmi quale task vuoi aggiornare. Esempio: 'cambia priorità task 2 in alta'.",
                "data": None,
            }

        return update_task(
            db=db,
            task_id=int(task_id),
            title=params.get("title"),
            description=params.get("description"),
            status=params.get("status"),
            priority=params.get("priority"),
            due_date=params.get("due_date"),
        )

    if action == "summarize_tasks":
        return summarize_tasks_with_llm(db)

    if action == "recommend_tasks":
        return recommend_tasks(db)

    return {
        "action": "fallback",
        "message": llm_result.get(
            "assistant_message",
            "Posso aiutarti solo con la gestione delle task.",
        ),
        "data": None,
    }


def rule_based_fallback(message: str, db: Session):
    normalized_message = message.lower().strip()

    if "riassumi" in normalized_message or "riepilogo" in normalized_message:
        return summarize_tasks(db)

    if "oggi" in normalized_message or "cosa devo fare" in normalized_message:
        return recommend_tasks(db)

    if "mostra" in normalized_message or "lista" in normalized_message:
        return list_tasks(db)

    return {
        "action": "fallback",
        "message": (
            "Non sono riuscito a usare Groq. "
            "Controlla GROQ_API_KEY oppure riprova con un comando semplice."
        ),
        "data": None,
    }

def deterministic_router(message: str, db: Session):
    normalized_message = message.lower().strip()

    if not normalized_message:
        return {
            "action": "fallback",
            "message": "Scrivi un messaggio per chiedermi qualcosa sulle tue task.",
            "data": None,
        }

    summary_keywords = [
        "riassumi",
        "riepilogo",
        "summary",
        "summarize",
        "overview",
    ]

    recommendation_keywords = [
        "cosa devo fare",
        "da dove inizio",
        "da cosa inizio",
        "cosa faccio oggi",
        "recommend",
        "where should i start",
    ]

    urgent_list_keywords = [
        "mostra task urgenti",
        "mostrami task urgenti",
        "mostra le task urgenti",
        "mostrami le task urgenti",
        "task urgenti",
        "urgent tasks",
        "high priority tasks",
    ]

    open_list_keywords = [
        "mostra task aperte",
        "mostrami task aperte",
        "mostra le task aperte",
        "mostrami le task aperte",
        "task aperte",
        "open tasks",
    ]

    done_list_keywords = [
        "mostra task completate",
        "mostrami task completate",
        "mostra le task completate",
        "mostrami le task completate",
        "task completate",
        "done tasks",
        "completed tasks",
    ]

    list_keywords = [
        "mostra task",
        "mostrami task",
        "mostra le task",
        "lista task",
        "vedi task",
        "list tasks",
        "show tasks",
    ]

    complete_keywords = [
        "completa task",
        "segna task",
        "segna la task",
        "segna #",
        "complete task",
        "mark task",
    ]


  
    # Important: summary has priority over recommendation.
    if any(keyword in normalized_message for keyword in summary_keywords):
        return summarize_tasks_with_llm(db)

    if any(keyword in normalized_message for keyword in recommendation_keywords):
        return recommend_tasks(db)

    if any(keyword in normalized_message for keyword in complete_keywords):
        task_id = extract_task_id(message)

        if task_id is None:
            return {
                "action": "complete_task",
                "message": "Dimmi quale task vuoi completare. Esempio: 'completa task 3'.",
                "data": None,
            }

        return complete_task(db=db, task_id=task_id)

    if any(keyword in normalized_message for keyword in urgent_list_keywords):
        return list_tasks(db=db, priority="high")

    if any(keyword in normalized_message for keyword in open_list_keywords):
        return list_tasks(db=db, status="open")

    if any(keyword in normalized_message for keyword in done_list_keywords):
        return list_tasks(db=db, status="done")

    if any(keyword in normalized_message for keyword in list_keywords):
        return list_tasks(db=db)

    return None

def handle_agent_message(message: str, db: Session):
    deterministic_result = deterministic_router(message, db)

    if deterministic_result is not None:
        return deterministic_result

    try:
        llm_result = call_groq_agent(message, db)
        return execute_llm_action(llm_result, db)
    except Exception as error:
        print(f"Groq agent error: {error}")
        return rule_based_fallback(message, db)