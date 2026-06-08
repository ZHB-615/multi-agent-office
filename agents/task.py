import datetime

def create_task(db, data):
    data.setdefault("status", "pending")
    data.setdefault("created_at", datetime.datetime.now().isoformat())
    db["tasks"].insert(data)
    return data

def complete_task(db, task_id):
    db["tasks"].update(task_id, {"status": "completed"})

def get_tasks(db, assignee_id=None, status=None):
    rows = list(db["tasks"].rows)
    if assignee_id:
        rows = [r for r in rows if r["assignee_id"] == assignee_id]
    if status:
        rows = [r for r in rows if r["status"] == status]
    return rows