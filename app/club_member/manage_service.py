# -*- coding: utf-8 -*-
"""社团信息修改 + 列表筛选/导出业务层（新增文件）。"""
import csv
import io
from datetime import datetime

from app.common.constants import ROLE_ADMIN
from app.common.result import Result
from app.club_member.query_repo import EXPORT_COLUMNS, ClubQueryRepository
from app.club_member.member_repo import MemberRepository

# 社长可直接修改的字段；name 与 category 属于管理员权限
LEADER_EDITABLE_FIELDS = ("description",)
ADMIN_ONLY_FIELDS = ("name", "category")
FIELD_LABELS = {"name": "社团名称", "category": "类别", "description": "简介"}


class ClubManageService:

    def __init__(self, member_repo: MemberRepository = None,
                 query_repo: ClubQueryRepository = None):
        self.member_repo = member_repo or MemberRepository()
        self.query_repo = query_repo or ClubQueryRepository()

    # ---------- 社团信息修改 ----------

    def update_club(self, club_id: int, operator_id: int, role: str, payload: dict) -> Result:
        club = self.member_repo.find_club(club_id)
        if club is None:
            return Result.fail("社团不存在")

        allowed = set(LEADER_EDITABLE_FIELDS) | set(ADMIN_ONLY_FIELDS)
        unknown = [key for key in payload if key not in allowed]
        if unknown:
            return Result.fail("不支持修改的字段：%s" % "、".join(unknown))

        if role != ROLE_ADMIN:
            if not self.member_repo.is_founder(club_id, operator_id):
                return Result.fail("无权修改其他社团信息", code=403)
            admin_only = [f for f in ADMIN_ONLY_FIELDS if f in payload]
            if admin_only:
                return Result.fail("仅系统管理员可修改：%s" % "、".join(
                    FIELD_LABELS[f] for f in admin_only), code=403)

        changes, labels = {}, []
        for field, new_value in payload.items():
            if isinstance(new_value, str):
                new_value = new_value.strip()
            if field in ADMIN_ONLY_FIELDS and not new_value:
                return Result.fail("%s不能为空" % FIELD_LABELS[field])
            old_value = club[field]
            if (old_value or "") == (new_value or ""):
                continue
            changes[field] = new_value
            labels.append("%s：%s -> %s" % (FIELD_LABELS[field],
                                            old_value or "空", new_value or "空"))

        if not changes:
            return Result.ok({"clubId": club_id, "changedFields": []}, "内容未变化")

        self.member_repo.update_club_fields(club_id, changes)
        self.member_repo.append_log(club_id, operator_id, "update_club", "；".join(labels))
        return Result.ok({"clubId": club_id, "changedFields": list(changes.keys())}, "保存成功")

    # ---------- 筛选 ----------

    @staticmethod
    def _parse_filters(params) -> dict:
        def text(key):
            return (params.get(key) or "").strip()

        def number(key):
            value = text(key)
            return int(value) if value.isdigit() else None

        return {"category": text("category"), "keyword": text("keyword"),
                "min_members": number("min_members"), "max_members": number("max_members"),
                "order": text("order")}

    def filter_clubs(self, params) -> Result:
        filters = self._parse_filters(params)
        min_m, max_m = filters["min_members"], filters["max_members"]
        if min_m is not None and max_m is not None and min_m > max_m:
            return Result.fail("成员数区间不合法：下限大于上限")
        items = self.query_repo.search(**filters)
        return Result.ok({"total": len(items), "items": items})

    # ---------- 导出 ----------

    def export_csv(self, params, operator_id: int) -> Result:
        filters = self._parse_filters(params)
        items = self.query_repo.search(**filters)
        if not items:
            return Result.fail("当前筛选条件下没有可导出的数据")

        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow([label for _, label in EXPORT_COLUMNS])
        for item in items:
            writer.writerow([item.get(key, "") for key, _ in EXPORT_COLUMNS])
        writer.writerow([])
        writer.writerow(["导出时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
        writer.writerow(["操作人", operator_id])

        content = "\ufeff" + buffer.getvalue()  # 加 BOM，Excel 打开中文不乱码
        filename = "clubs_%s.csv" % datetime.now().strftime("%Y%m%d%H%M%S")
        return Result.ok({"filename": filename, "content": content, "count": len(items)})
