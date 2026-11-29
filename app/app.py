"""
校园社团管理系统 —— 用户与权限模块（第二位成员负责）
技术栈：Python + Flask + SQLite（可平滑切换 MySQL）
功能：注册、登录、退出、获取当前用户、登录校验、角色权限校验
运行：pip install flask werkzeug
      python app.py
"""

from functools import wraps
from datetime import datetime
import sqlite3

from flask import Flask, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# 生产环境请换成随机长密钥，并放到环境变量
app.secret_key = "club-management-secret-key-2026"

DB_PATH = "club.db"


# ---------------- 数据库初始化 ----------------
def get_db():
    """获取数据库连接，每行结果以字典形式返回。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """首次运行时创建用户表（社团表、成员表由其他成员补充）。"""
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS user (
            user_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            username     TEXT NOT NULL UNIQUE,
            password     TEXT NOT NULL,
            real_name    TEXT,
            role         TEXT NOT NULL DEFAULT 'student',
            phone        TEXT,
            create_time  TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


# ---------------- 权限校验装饰器 ----------------
def login_required(f):
    """校验是否已登录，未登录返回 401。"""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"code": 401, "msg": "未登录，请先登录"}), 401
        return f(*args, **kwargs)
    return wrapper


def role_required(*roles):
    """校验当前用户角色是否在允许列表中，否则返回 403。"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return jsonify({"code": 401, "msg": "未登录，请先登录"}), 401
            if session.get("role") not in roles:
                return jsonify({"code": 403, "msg": "权限不足"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator


# ---------------- 接口 1：注册 ----------------
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()
    real_name = data.get("real_name")
    phone = data.get("phone")

    # 参数校验
    if not username or not password:
        return jsonify({"code": 400, "msg": "用户名和密码不能为空"}), 400
    if len(password) < 6:
        return jsonify({"code": 400, "msg": "密码长度至少 6 位"}), 400

    conn = get_db()
    cur = conn.cursor()
    # 检查用户名是否已存在
    cur.execute("SELECT user_id FROM user WHERE username = ?", (username,))
    if cur.fetchone():
        conn.close()
        return jsonify({"code": 400, "msg": "用户名已被注册"}), 400

    # 密码加盐哈希存储，绝不存明文
    hashed = generate_password_hash(password)
    cur.execute(
        "INSERT INTO user (username, password, real_name, role, phone, create_time) "
        "VALUES (?, ?, ?, 'student', ?, ?)",
        (username, hashed, real_name, phone, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    return jsonify({"code": 200, "msg": "注册成功", "data": {"userId": new_id}})


# ---------------- 接口 2：登录 ----------------
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()

    if not username or not password:
        return jsonify({"code": 400, "msg": "用户名和密码不能为空"}), 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id, username, password, role FROM user WHERE username = ?",
        (username,),
    )
    row = cur.fetchone()
    conn.close()

    # 账号不存在或密码不匹配
    if row is None or not check_password_hash(row["password"], password):
        return jsonify({"code": 401, "msg": "账号或密码错误"}), 401

    # 写入会话，后续接口凭 session 判断登录态
    session["user_id"] = row["user_id"]
    session["username"] = row["username"]
    session["role"] = row["role"]

    return jsonify({
        "code": 200,
        "msg": "登录成功",
        "data": {
            "user": {
                "userId": row["user_id"],
                "username": row["username"],
                "role": row["role"],
            }
        },
    })


# ---------------- 接口 3：获取当前用户信息 ----------------
@app.route("/api/me", methods=["GET"])
@login_required
def me():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id, username, real_name, role, phone FROM user WHERE user_id = ?",
        (session["user_id"],),
    )
    row = cur.fetchone()
    conn.close()
    if row is None:
        return jsonify({"code": 401, "msg": "用户不存在"}), 401
    return jsonify({
        "code": 200,
        "msg": "查询成功",
        "data": {
            "userId": row["user_id"],
            "username": row["username"],
            "real_name": row["real_name"],
            "role": row["role"],
            "phone": row["phone"],
        },
    })


# ---------------- 接口 4：退出登录 ----------------
@app.route("/api/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return jsonify({"code": 200, "msg": "退出成功"})


# ---------------- 示例：仅管理员可访问的测试接口 ----------------
@app.route("/api/admin/dashboard", methods=["GET"])
@role_required("admin")
def admin_dashboard():
    return jsonify({"code": 200, "msg": "欢迎管理员", "data": {"role": session["role"]}})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
