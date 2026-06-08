import datetime

def create_notice(db, data):
    data.setdefault("published_at", datetime.datetime.now().isoformat())
    db["notices"].insert(data)
    return data

def get_notices(db, target_dept=None):
    rows = list(db["notices"].rows)
    if target_dept:
        rows = [r for r in rows if r["target_dept"] == target_dept]
    return rows