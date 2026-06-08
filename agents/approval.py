import datetime
import sqlite_utils
from . import org  # 使用人事助手模块

def create_approval(db, data):
    """创建审批，自动查找领导，返回审批记录"""
    emp = org.EMPLOYEES[0] if data.get("employee_id") == "001" else None  # 当前简化
    # 真实场景可以从数据库查
    leader = org.get_leader(data["employee_id"]) if data.get("employee_id") else None
    data["leader_id"] = leader["id"] if leader else "unknown"
    data["leader_name"] = leader["name"] if leader else "系统管理员"
    data.setdefault("status", "pending")
    data.setdefault("created_at", datetime.datetime.now().isoformat())
    db["approvals"].insert(data)

    # 请假自动建交接任务
    if data.get("type") in ["年假", "调休", "事假"]:
        task_data = {
            "title": f"{data['employee_name']}请假期间工作交接",
            "assignee_id": data["employee_id"],
            "assignee_name": data["employee_name"],
            "deadline": data.get("date", "休假前"),
            "status": "pending",
            "created_at": datetime.datetime.now().isoformat()
        }
        db["tasks"].insert(task_data)
    return data