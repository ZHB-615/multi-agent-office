from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import sqlite_utils
import sqlite3
import datetime
import json
import os
import logging
import requests
from agents import org, approval, task, notice, comm, knowledge, memory

logging.basicConfig(level=logging.INFO)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ============ 1. 初始化数据库 ============
conn = sqlite3.connect("officemate.db", check_same_thread=False)
db = sqlite_utils.Database(conn)

# ============ 2. 初始化所有数据表 ============
if "employees" not in db.table_names():
    db["employees"].insert_all(org.EMPLOYEES, pk="id")
if "tasks" not in db.table_names():
    db["tasks"].insert({
        "title": "示例",
        "assignee_id": "001",
        "assignee_name": "张三",
        "deadline": "2026-05-10",
        "status": "pending",
        "created_at": datetime.datetime.now().isoformat()
    })
if "approvals" not in db.table_names():
    db["approvals"].insert({
        "employee_id": "001",
        "employee_name": "张三",
        "type": "年假",
        "detail": "示例",
        "date": "2026-05-15",
        "leader_id": "101",
        "leader_name": "赵六",
        "status": "pending",
        "created_at": datetime.datetime.now().isoformat()
    })
if "notices" not in db.table_names():
    db["notices"].insert({
        "title": "欢迎",
        "content": "系统就绪",
        "target_dept": "研发部",
        "publisher": "行政部",
        "published_at": datetime.datetime.now().isoformat()
    })
knowledge.init_db(db)
memory.init_db(db)

# ============ 3. 飞书相关函数（HTTP 回调模式）============

def get_fei_token():
    """获取飞书 tenant_access_token"""
    app_id = os.getenv("FEISHU_APP_ID")
    app_secret = os.getenv("FEISHU_APP_SECRET")
    if not app_id or not app_secret:
        logging.error("缺少飞书环境变量")
        return None
    try:
        resp = requests.post(
            "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
            json={"app_id": app_id, "app_secret": app_secret}
        )
        data = resp.json()
        token = data.get("tenant_access_token")
        if not token:
            logging.error(f"获取飞书token失败: {data}")
        return token
    except Exception as e:
        logging.error(f"请求飞书token异常: {e}")
        return None

def send_fei_message(chat_id, text):
    """通过飞书 API 发送消息"""
    token = get_fei_token()
    if not token:
        return
    try:
        content = json.dumps({"text": text})
        resp = requests.post(
            "https://open.feishu.cn/open-apis/im/v1/messages",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            json={
                "receive_id": chat_id,
                "msg_type": "text",
                "content": content
            },
            params={"receive_id_type": "chat_id"}
        )
        data = resp.json()
        if data.get("code") == 0:
            logging.info(f"回复成功: {data.get('data',{}).get('message_id')}")
        else:
            logging.error(f"回复失败: {data}")
    except Exception as e:
        logging.error(f"发送飞书消息异常: {e}")

@app.post("/api/feishu/event")
async def feishu_event(request: Request):
    """飞书事件回调入口"""
    body = await request.body()
    try:
        data = json.loads(body)
    except:
        return {"code": -1, "msg": "invalid json"}

    event_type = data.get("header", {}).get("event_type") or data.get("type", "")

    # URL 验证
    if event_type == "url_verification":
        challenge = data.get("challenge", "")
        logging.info(f"飞书URL验证，challenge: {challenge}")
        return {"challenge": challenge}

    # 消息事件处理
    if event_type == "im.message.receive_v1":
        event = data.get("event", {})
        message = event.get("message", {})
        
        if message.get("message_type") == "text" or message.get("msg_type") == "text":
            chat_id = message.get("chat_id")
            
            # 用户 open_id 在 sender.sender_id.open_id
            sender = event.get("sender", {})
            sender_id = sender.get("sender_id", {})
            user_open_id = sender_id.get("open_id") or sender.get("open_id")
            
            # 消息内容
            content_str = message.get("content", "{}")
            try:
                text = json.loads(content_str).get("text", "")
            except:
                text = ""
            
            if text and chat_id and user_open_id:
                logging.info(f"飞书消息: {text}, 用户: {user_open_id}")
                reply = comm.process_message(db, user_open_id, "用户", text)
                send_fei_message(chat_id, reply)

    return {"code": 0}

# ============ 4. API 路由 ============
@app.get("/api/employees")
def get_all_employees():
    return list(db["employees"].rows)

@app.get("/api/employees/search")
def search_employee(keyword: str = ""):
    return org.search_employee(keyword)

@app.get("/api/employees/{emp_id}/leader")
def get_leader(emp_id: str):
    return org.get_leader(emp_id)

@app.get("/api/departments/{dept}/members")
def get_dept_members(dept: str):
    return org.get_department_members(dept)

@app.get("/api/tasks")
def get_tasks(assignee_id: str = None, status: str = None):
    return task.get_tasks(db, assignee_id, status)

@app.post("/api/tasks")
async def create_task(request: Request):
    data = await request.json()
    return task.create_task(db, data)

@app.post("/api/approvals")
async def create_approval(request: Request):
    data = await request.json()
    return approval.create_approval(db, data)

@app.get("/api/approvals")
def get_approvals(employee_id: str = None, status: str = None):
    rows = list(db["approvals"].rows)
    if employee_id:
        rows = [r for r in rows if r["employee_id"] == employee_id]
    if status:
        rows = [r for r in rows if r["status"] == status]
    return rows

@app.get("/api/notices")
def get_notices(target_dept: str = None):
    return notice.get_notices(db, target_dept)

@app.post("/api/notices")
async def create_notice(request: Request):
    data = await request.json()
    return notice.create_notice(db, data)

# -- 核心 AI 对话入口 --
@app.post("/api/chat")
async def chat(request: Request):
    data = await request.json()
    user_message = data["message"]
    reply = comm.process_message(db, user_id="001", user_name="张三", user_message=user_message)
    return {"reply": reply}

# -- 对话历史接口 --
@app.get("/api/conversations")
def get_conversations(user_id: str = "001", limit: int = 30):
    return memory.load_history(db, user_id, limit=limit)

# -- 前端页面 --
@app.get("/")
def serve_chat():
    return FileResponse("chat.html")
