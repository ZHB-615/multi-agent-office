import json
import os
from openai import OpenAI
from agents import org, approval, task, notice, knowledge, memory
import datetime

# 初始化 AI 客户端
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

def call_ai(user_message, history=None):
    """调用大模型解析用户意图"""
    system_prompt = """你是 OfficeMate 办公助手的智能大脑。你的任务是分析用户输入，并输出一个 JSON 来决定下一步操作。

可用的操作 (action) 和参数 (params)：
- chat: 闲聊、问候、询问你是谁。params: { "reply": "你的友好回复" }
- query_employee: 根据姓名查找员工。params: { "keyword": "姓名" }
- query_department_members: 查找部门所有成员。params: { "department": "部门名称（如：研发部、财务部、总经办、行政部）" }
- create_approval: 提交请假、报销、休假等申请。params: { "type": "年假/事假/病假/调休/报销", "date": "请假的日期或时间描述" }
- create_task: 创建新任务。params: { "title": "任务标题", "assignee_name": "负责人姓名（如：李四）" }
- view_tasks: 查看任务列表。params: { "filter": "all 或 pending" }
- complete_task: 完成任务。params: { "keyword": "任务关键词" }
- publish_notice: 发布公告。params: { "title": "公告标题", "content": "公告内容", "department": "目标部门" }
- view_notices: 查看公告。params: { "department": "部门名称" }
- search_knowledge: 查知识库（如规章制度）。params: { "query": "搜索关键词" }

示例：
用户输入："查一下研发部有谁" -> { "action": "query_department_members", "params": { "department": "研发部" } }
用户输入："你是谁" -> { "action": "chat", "params": { "reply": "我是 OfficeMate 办公助手，可以帮你处理人事查询、请假审批、任务分配等事务。" } }
用户输入："帮我查一下张三" -> { "action": "query_employee", "params": { "keyword": "张三" } }

只返回 JSON，不要加任何额外说明。"""

    messages = [{"role": "system", "content": system_prompt}]
    if history:
        for h in history[-6:]:  # 最近3轮对话
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="qwen-turbo",
            messages=messages,
            temperature=0.1,
            max_tokens=300
        )
        raw = response.choices[0].message.content.strip()
        if raw.startswith("```json"): raw = raw[7:]
        if raw.startswith("```"): raw = raw[3:]
        if raw.endswith("```"): raw = raw[:-3]
        return json.loads(raw.strip())
    except Exception as e:
        print(f"AI调用失败: {e}")
        return {"action": "chat", "params": {"reply": "抱歉，我的大脑暂时短路了，请稍后再试。"}}

def process_message(db, user_id, user_name, user_message):
    # 加载记忆
    history = memory.load_history(db, user_id, limit=10)

    # 调用 AI 解析意图
    ai_result = call_ai(user_message, history)

    action = ai_result.get("action", "chat")
    params = ai_result.get("params", {})

    # 根据 action 调用对应的智能体模块
    if action == "chat":
        reply = params.get("reply", "我在听。")
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "query_employee":
        keyword = params.get("keyword")
        emps = org.search_employee(keyword)
        if emps:
            emp = emps[0]
            leader = org.get_leader(emp["id"])
            reply = f"{emp['name']}，{emp['department']}，邮箱{emp['email']}，领导{leader['name'] if leader else '无'}。"
        else:
            reply = f"未找到 {keyword} 的信息。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "query_department_members":
        dept = params.get("department")
        members = org.get_department_members(dept)
        if members:
            names = "、".join([m["name"] for m in members])
            reply = f"{dept}的同事有：{names}。"
        else:
            reply = f"未找到 {dept}。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "create_approval":
        data = {
            "employee_id": user_id,
            "employee_name": user_name,
            "type": params.get("type", "其他"),
            "detail": user_message,
            "date": params.get("date", "未指定"),
        }
        result = approval.create_approval(db, data)
        reply = f"已提交{result['type']}申请，审批人：{result['leader_name']}。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "create_task":
        title = params.get("title", "新任务")
        assignee_name = params.get("assignee_name", "李四")
        emp_list = org.search_employee(assignee_name)
        assignee_id = emp_list[0]["id"] if emp_list else "002"
        data = {"title": title, "assignee_id": assignee_id, "assignee_name": assignee_name, "deadline": "待定"}
        task.create_task(db, data)
        reply = f"任务「{title}」已创建，负责人：{assignee_name}。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "view_tasks":
        filter_type = params.get("filter", "all")
        tasks_list = task.get_tasks(db, status="pending" if filter_type == "pending" else None)
        if tasks_list:
            lines = "\n".join([f"- {t['title']} ({t['assignee_name']}, {t['status']})" for t in tasks_list])
            reply = f"任务列表：\n{lines}"
        else:
            reply = "目前没有任务。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "complete_task":
        keyword = params.get("keyword")
        tasks_list = task.get_tasks(db, status="pending")
        found = None
        for t in tasks_list:
            if keyword in t["title"]:
                found = t
                break
        if found:
            task.complete_task(db, found["rowid"])
            reply = f"任务「{found['title']}」已标记完成。"
        else:
            reply = f"未找到待办任务：{keyword}。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "publish_notice":
        dept = params.get("department", "研发部")
        notice_data = {
            "title": params.get("title", "通知"),
            "content": params.get("content", user_message),
            "target_dept": dept,
            "publisher": "行政部",
        }
        notice.create_notice(db, notice_data)
        reply = f"公告已发布至{dept}。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "view_notices":
        dept = params.get("department")
        notices_list = notice.get_notices(db, dept)
        if notices_list:
            lines = "\n".join([f"- {n['title']} ({n['target_dept']})" for n in notices_list])
            reply = f"公告列表：\n{lines}"
        else:
            reply = "暂无公告。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    if action == "search_knowledge":
        query = params.get("query")
        docs = knowledge.search_knowledge(db, query)
        if docs:
            reply = "找到以下知识：\n" + "\n".join([f"- {d['title']}: {d['content']}" for d in docs])
        else:
            reply = "知识库中没有相关内容。"
        memory.save_message(db, user_id, "user", user_message)
        memory.save_message(db, user_id, "assistant", reply)
        return reply

    # 兜底
    reply = "我不确定怎么处理这个请求，请换个说法试试。"
    memory.save_message(db, user_id, "user", user_message)
    memory.save_message(db, user_id, "assistant", reply)
    return reply