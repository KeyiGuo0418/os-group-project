# -*- coding: utf-8 -*-
"""社团列表筛选与导出的数据库读写（新增文件）。"""
from typing import List

from app.repository.db import get_connection

# 导出列：字段名 -> 表头，导出内容与页面展示保持一致
EXPORT_COLUMNS = [
    ("club_id", "社团编号"),
    ("name", "社团名称"),
    ("category", "类别"),
    ("description", "简介"),
    ("member_count", "成员人数"),
    ("created_at", "成立时间"),
]


class ClubQueryRepository:

    def search(self, category: str = "", keyword: str = "",
               min_members: int = None, max_members: int = None,
               order: str = "") -> List[dict]:
        """按条件查询社团；参数为空表示该条件不参与过滤。"""
        sql = "SELECT club_id, name, category, description, member_count, created_at FROM clubs"
        conditions, params = [], []
        if category:
            conditions.append("category = ?")
            params.append(category)
        if keyword:
            conditions.append("name LIKE ?")
            params.append("%%%s%%" % keyword.replace("%", ""))
        if min_members is not None:
            conditions.append("member_count >= ?")
            params.append(min_members)
        if max_members is not None:
            conditions.append("member_count <= ?")
            params.append(max_members)
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        if order == "members_desc":
            sql += " ORDER BY member_count DESC, club_id ASC"
        elif order == "created_desc":
            sql += " ORDER BY created_at DESC"
        else:
            sql += " ORDER BY club_id ASC"

        conn = get_connection()
        rows = conn.execute(sql, tuple(params)).fetchall()
        conn.close()
        return [dict(row) for row in rows]
