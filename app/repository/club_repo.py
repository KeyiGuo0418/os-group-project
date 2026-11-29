"""
社团数据访问层：社团表、成员关系表的增删改查。
"""
from typing import Optional, List
from app.model.club import Club
from app.model.join_request import JoinRequest
from app.repository.db import get_connection


class ClubRepository:

    # ---------- 社团表 ----------

    def find_by_name(self, name: str) -> Optional[Club]:
        conn = get_connection()
        row = conn.execute(
            "SELECT club_id, name, description, founder_id, category, created_at, member_count "
            "FROM clubs WHERE name = ?",
            (name,),
        ).fetchone()
        conn.close()
        return Club.from_row(tuple(row)) if row else None

    def find_by_id(self, club_id: int) -> Optional[Club]:
        conn = get_connection()
        row = conn.execute(
            "SELECT club_id, name, description, founder_id, category, created_at, member_count "
            "FROM clubs WHERE club_id = ?",
            (club_id,),
        ).fetchone()
        conn.close()
        return Club.from_row(tuple(row)) if row else None

    def save(self, club: Club) -> int:
        """新增社团，返回自增主键。"""
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO clubs (name, description, founder_id, category, created_at, member_count) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (club.name, club.description, club.founder_id, club.category,
             club.created_at, club.member_count),
        )
        conn.commit()
        club_id = cursor.lastrowid
        conn.close()
        return club_id

    def list_all(self) -> List[Club]:
        conn = get_connection()
        rows = conn.execute(
            "SELECT club_id, name, description, founder_id, category, created_at, member_count "
            "FROM clubs ORDER BY club_id"
        ).fetchall()
        conn.close()
        return [Club.from_row(tuple(r)) for r in rows]

    # ---------- 成员关系表 ----------

    def is_member(self, club_id: int, user_id: int) -> bool:
        conn = get_connection()
        row = conn.execute(
            "SELECT 1 FROM club_members WHERE club_id = ? AND user_id = ?",
            (club_id, user_id),
        ).fetchone()
        conn.close()
        return row is not None

    def add_member(self, club_id: int, user_id: int, joined_at: str) -> None:
        conn = get_connection()
        conn.execute(
            "INSERT INTO club_members (club_id, user_id, joined_at) VALUES (?, ?, ?)",
            (club_id, user_id, joined_at),
        )
        # 同步更新社团人数
        conn.execute(
            "UPDATE clubs SET member_count = member_count + 1 WHERE club_id = ?",
            (club_id,),
        )
        conn.commit()
        conn.close()

    # ---------- 入社申请表 ----------

    def save_request(self, req: JoinRequest) -> int:
        conn = get_connection()
        cursor = conn.execute(
            "INSERT INTO join_requests (club_id, student_id, reason, status, created_at, reviewed_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (req.club_id, req.student_id, req.reason, req.status,
             req.created_at, req.reviewed_at),
        )
        conn.commit()
        request_id = cursor.lastrowid
        conn.close()
        return request_id

    def find_request(self, request_id: int) -> Optional[JoinRequest]:
        conn = get_connection()
        row = conn.execute(
            "SELECT request_id, club_id, student_id, reason, status, created_at, reviewed_at "
            "FROM join_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        conn.close()
        return JoinRequest.from_row(tuple(row)) if row else None

    def has_pending_request(self, club_id: int, student_id: int) -> bool:
        conn = get_connection()
        row = conn.execute(
            "SELECT 1 FROM join_requests WHERE club_id = ? AND student_id = ? AND status = 'pending'",
            (club_id, student_id),
        ).fetchone()
        conn.close()
        return row is not None

    def update_request_status(self, request_id: int, status: str, reviewed_at: str) -> None:
        conn = get_connection()
        conn.execute(
            "UPDATE join_requests SET status = ?, reviewed_at = ? WHERE request_id = ?",
            (status, reviewed_at, request_id),
        )
        conn.commit()
        conn.close()
