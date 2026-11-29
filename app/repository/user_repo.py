"""
用户数据访问层：只做数据库读写，不判断业务规则。
"""
from typing import Optional
from app.model.user import User
from app.repository.db import get_connection


class UserRepository:

    def find_by_username(self, username: str) -> Optional[User]:
        conn = get_connection()
        row = conn.execute(
            "SELECT user_id, username, password, real_name, role, student_no "
            "FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        conn.close()
        return User.from_row(tuple(row)) if row else None

    def find_by_id(self, user_id: int) -> Optional[User]:
        conn = get_connection()
        row = conn.execute(
            "SELECT user_id, username, password, real_name, role, student_no "
            "FROM users WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        conn.close()
        return User.from_row(tuple(row)) if row else None
