# -*- coding: utf-8 -*-
"""成员管理的数据库读写（新增文件，不改动他人代码）。

表结构沿用 app/repository/db.py 中已定义的 users / clubs / club_members / join_requests。
"""
from typing import List, Optional

from app.repository.db import get_connection


class MemberRepository:

    def find_club(self, club_id: int):
        conn = get_connection()
        row = conn.execute(
            "SELECT club_id, name, description, founder_id, category, member_count "
            "FROM clubs WHERE club_id = ?", (club_id,)).fetchone()
        conn.close()
        return row

    def is_founder(self, club_id: int, user_id: int) -> bool:
        club = self.find_club(club_id)
        return club is not None and club["founder_id"] == user_id

    def is_member(self, club_id: int, user_id: int) -> bool:
        conn = get_connection()
        row = conn.execute(
            "SELECT 1 FROM club_members WHERE club_id = ? AND user_id = ?",
            (club_id, user_id)).fetchone()
        conn.close()
        return row is not None

    def list_members(self, club_id: int) -> List[dict]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT cm.user_id, u.username, u.real_name, u.student_no, cm.joined_at "
            "FROM club_members cm JOIN users u ON u.user_id = cm.user_id "
            "WHERE cm.club_id = ? ORDER BY cm.joined_at", (club_id,)).fetchall()
        club = self.find_club(club_id)
        conn.close()
        founder_id = club["founder_id"] if club else None
        return [{
            "userId": r["user_id"],
            "username": r["username"],
            "realName": r["real_name"],
            "studentNo": r["student_no"],
            "joinedAt": r["joined_at"],
            "isFounder": r["user_id"] == founder_id,
        } for r in rows]

    def delete_member(self, club_id: int, user_id: int) -> None:
        """删除成员并同步人数，两条写操作放在同一事务里。"""
        conn = get_connection()
        try:
            conn.execute("DELETE FROM club_members WHERE club_id = ? AND user_id = ?",
                         (club_id, user_id))
            conn.execute(
                "UPDATE clubs SET member_count = MAX(member_count - 1, 0) WHERE club_id = ?",
                (club_id,))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def count_members(self, club_id: int) -> int:
        club = self.find_club(club_id)
        return club["member_count"] if club else 0

    def update_club_fields(self, club_id: int, fields: dict) -> None:
        assignments = ", ".join("%s = ?" % key for key in fields)
        conn = get_connection()
        try:
            conn.execute("UPDATE clubs SET %s WHERE club_id = ?" % assignments,
                         tuple(fields.values()) + (club_id,))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def append_log(self, club_id: int, operator_id: int, action: str, detail: str) -> None:
        """操作日志写入 join_requests 之外的新增表 club_logs（用 CREATE IF NOT EXISTS 自建，
        不改动 db.py 的建表语句）。"""
        conn = get_connection()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS club_logs (
                log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                club_id     INTEGER NOT NULL,
                operator_id INTEGER NOT NULL,
                action      TEXT NOT NULL,
                detail      TEXT NOT NULL DEFAULT '',
                created_at  TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "INSERT INTO club_logs (club_id, operator_id, action, detail, created_at) "
            "VALUES (?, ?, ?, ?, datetime('now', 'localtime'))",
            (club_id, operator_id, action, detail))
        conn.commit()
        conn.close()

    def find_logs(self, club_id: int, action: str = "") -> List[dict]:
        conn = get_connection()
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS club_logs (
                log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                club_id     INTEGER NOT NULL,
                operator_id INTEGER NOT NULL,
                action      TEXT NOT NULL,
                detail      TEXT NOT NULL DEFAULT '',
                created_at  TEXT NOT NULL
            )
            """
        )
        if action:
            rows = conn.execute(
                "SELECT * FROM club_logs WHERE club_id = ? AND action = ? ORDER BY log_id",
                (club_id, action)).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM club_logs WHERE club_id = ? ORDER BY log_id",
                (club_id,)).fetchall()
        conn.close()
        return [dict(row) for row in rows]
