# 模拟组织数据，可替换为数据库查询
EMPLOYEES = [
    {"id": "001", "name": "张三", "department": "研发部", "leader_id": "101", "email": "zhangsan@company.com"},
    {"id": "002", "name": "李四", "department": "研发部", "leader_id": "101", "email": "lisi@company.com"},
    {"id": "003", "name": "王五", "department": "研发部", "leader_id": "101", "email": "wangwu@company.com"},
    {"id": "101", "name": "赵六", "department": "研发部", "leader_id": "200", "email": "zhaoliu@company.com"},
    {"id": "200", "name": "钱总", "department": "总经办", "leader_id": None, "email": "qianzong@company.com"},
    {"id": "301", "name": "孙七", "department": "财务部", "leader_id": "302", "email": "sunqi@company.com"},
    {"id": "302", "name": "周八", "department": "财务部", "leader_id": "200", "email": "zhouba@company.com"},
    {"id": "303", "name": "吴九", "department": "财务部", "leader_id": "302", "email": "wujiu@company.com"},
]

def search_employee(keyword):
    return [e for e in EMPLOYEES if e["name"] == keyword or e["id"] == keyword]

def get_leader(emp_id):
    emp = next((e for e in EMPLOYEES if e["id"] == emp_id), None)
    if emp and emp["leader_id"]:
        return next((e for e in EMPLOYEES if e["id"] == emp["leader_id"]), None)
    return None

def get_department_members(dept):
    return [e for e in EMPLOYEES if e["department"] == dept]