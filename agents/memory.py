import sqlite_utils

def init_db(db):
    if "conversations" not in db.table_names():
        # conversation_id, user_id, role, content, timestamp
        db["conversations"].insert({
            "user_id": "001",
            "role": "assistant",
            "content": "你好，我是办公助手。",
            "timestamp": "2026-05-06T00:00:00"
        })

def load_history(db, user_id, limit=5):
    rows = db["conversations"].rows_where("user_id = ?", [user_id], order_by="timestamp desc", limit=limit)
    return list(rows)[::-1]  # 倒序变正序

def save_message(db, user_id, role, content):
    db["conversations"].insert({
        "user_id": user_id,
        "role": role,
        "content": content,
        "timestamp": __import__("datetime").datetime.now().isoformat()
    })