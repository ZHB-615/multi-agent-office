# 简单的文档检索
import sqlite_utils

def init_db(db):
    if "documents" not in db.table_names():
        db["documents"].insert({
            "title": "公司年假制度",
            "content": "员工每年享有5天带薪年假，需提前3天申请。",
            "created_at": "2026-05-01"
        })
        db["documents"].insert({
            "title": "报销流程",
            "content": "报销需提交发票，经部门经理审批后交财务部。",
            "created_at": "2026-05-01"
        })

def search_knowledge(db, query):
    """简单的关键词匹配，可升级为语义搜索"""
    results = []
    for doc in db["documents"].rows:
        if query in doc["title"] or query in doc["content"]:
            results.append(doc)
    return results