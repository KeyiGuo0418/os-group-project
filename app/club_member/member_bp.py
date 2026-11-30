# -*- coding: utf-8 -*-
"""成员管理、社团信息修改、筛选导出的接口层（新增文件，Blueprint）。

只新增本文件，不改动 app/app.py 里的任何函数；注册方式见交付说明。
登录与角色校验复用 app/app.py 中的 login_required / role_required，
因此本文件在 app.py 末尾导入注册，避免循环导入。
"""
from flask import Blueprint, Response, jsonify, request, session

from app.club_member.manage_service import ClubManageService
from app.club_member.member_service import MemberService

member_bp = Blueprint("member_bp", __name__, url_prefix="/api/clubs")

member_service = MemberService()
club_manage_service = ClubManageService()

HTTP_STATUS = {0: 200, 401: 401, 403: 403, 404: 404, 500: 500}


def _reply(result):
    """业务层成功 code=0，一般失败 code=1，统一映射成 HTTP 状态码。"""
    return jsonify({"code": result.code, "msg": result.message, "data": result.data}), \
        HTTP_STATUS.get(result.code, 400)


def _current():
    return session.get("user_id"), session.get("role")


# ---------- 成员管理 ----------

@member_bp.get("/<int:club_id>/members")
def list_members(club_id):
    operator_id, role = _current()
    if operator_id is None:
        return jsonify({"code": 401, "msg": "未登录，请先登录", "data": None}), 401
    return _reply(member_service.list_members(club_id, operator_id, role))


@member_bp.delete("/<int:club_id>/members/<int:user_id>")
def remove_member(club_id, user_id):
    operator_id, role = _current()
    if operator_id is None:
        return jsonify({"code": 401, "msg": "未登录，请先登录", "data": None}), 401
    reason = request.args.get("reason", "")
    return _reply(member_service.remove_member(club_id, operator_id, role, user_id, reason))


@member_bp.post("/<int:club_id>/leave")
def leave_club(club_id):
    operator_id, _role = _current()
    if operator_id is None:
        return jsonify({"code": 401, "msg": "未登录，请先登录", "data": None}), 401
    return _reply(member_service.leave_club(club_id, operator_id))


# ---------- 社团信息修改 ----------

@member_bp.put("/<int:club_id>")
def update_club(club_id):
    operator_id, role = _current()
    if operator_id is None:
        return jsonify({"code": 401, "msg": "未登录，请先登录", "data": None}), 401
    payload = request.get_json(silent=True) or {}
    if not payload:
        return jsonify({"code": 400, "msg": "未提交任何修改内容", "data": None}), 400
    return _reply(club_manage_service.update_club(club_id, operator_id, role, payload))


# ---------- 列表筛选与导出 ----------

@member_bp.get("")
def filter_clubs():
    operator_id, _role = _current()
    if operator_id is None:
        return jsonify({"code": 401, "msg": "未登录，请先登录", "data": None}), 401
    return _reply(club_manage_service.filter_clubs(request.args))


@member_bp.get("/export")
def export_clubs():
    operator_id, _role = _current()
    if operator_id is None:
        return jsonify({"code": 401, "msg": "未登录，请先登录", "data": None}), 401
    result = club_manage_service.export_csv(request.args, operator_id)
    if not result.success:
        return _reply(result)
    data = result.data
    return Response(
        data["content"].encode("utf-8"),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=%s" % data["filename"]},
    )
