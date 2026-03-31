from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title=os.getenv("APP_NAME", "Midterm DevOps App"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "root"),
        database=os.getenv("DB_NAME", "devops_db"),
    )

class Task(BaseModel):
    title: str
    description: Optional[str] = ""

# ── Health Check ──────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok"}

# ── About ─────────────────────────────────────────────────────
@app.get("/about")
def about():
    return {
        "ho_ten": "Nguyễn Thanh Phước",
        "mssv": "2251220061",
        "lop": "22CT2",
        "app_name": os.getenv("APP_NAME", "Midterm DevOps App"),
    }

# ── GET all tasks ──────────────────────────────────────────────
@app.get("/tasks", response_model=List[dict])
def get_tasks():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    db.close()
    return rows

# ── POST create task ───────────────────────────────────────────
@app.post("/tasks", status_code=201)
def create_task(task: Task):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description) VALUES (%s, %s)",
        (task.title, task.description),
    )
    db.commit()
    new_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"id": new_id, "title": task.title, "description": task.description}

# ── PUT update task ────────────────────────────────────────────
@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE tasks SET title=%s, description=%s WHERE id=%s",
        (task.title, task.description, task_id),
    )
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    db.commit()
    cursor.close()
    db.close()
    return {"id": task_id, "title": task.title, "description": task.description}

# ── DELETE task ────────────────────────────────────────────────
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    db.commit()
    cursor.close()
    db.close()
    return {"message": "Deleted"}
