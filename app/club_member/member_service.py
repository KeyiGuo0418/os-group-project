# -*- coding: utf-8 -*-
"""成员管理业务层（新增文件）：越权判断、移除原因、人数同步与日志。"""
from app.common.constants import ROLE_ADMIN
from app.common.result import Result
from app.club_member.member_repo import MemberRepository


class MemberService:

    def __init__(self, member_repo: MemberRepository = None):
        self.repo = member_repo or MemberRepository()

    def _check_manage_right(self, club_id: int, operator_id: int, role: str):
        """管理员可管理任意社团，社长只能管理本社团，其余角色无权管理。

        返回 Result 表示无权限，返回 None 表示校验通过。
        """
        if self.repo.find_club(club_id) is None:
            return Result.fail("社团不存在")
        if role == ROLE_ADMIN or self.repo.is_founder(club_id, operator_id):
            return None
        return Result.fail("无权操作其他社团数据", code=403)

    def list_members(self, club_id: int, operator_id: int, role: str) -> Result:
        """成员名单：管理员、社长与社团成员均可查看。"""
        if self.repo.find_club(club_id) is None:
            return Result.fail("社团不存在")
        if not (role == ROLE_ADMIN or self.repo.is_founder(club_id, operator_id)
                or self.repo.is_member(club_id, operator_id)):
            return Result.fail("无权查看该社团成员名单", code=403)
        members = self.repo.list_members(club_id)
        return Result.ok({"clubId": club_id, "total": len(members), "items": members})

    def remove_member(self, club_id: int, operator_id: int, role: str,
                      target_user_id: int, reason: str) -> Result:
        err = self._check_manage_right(club_id, operator_id, role)
        if err is not None:
            return err
        reason = (reason or "").strip()
        if not reason:
            return Result.fail("移除成员必须填写原因")
        if not self.repo.is_member(club_id, target_user_id):
            return Result.fail("该用户不是本社团成员")
        if self.repo.is_founder(club_id, target_user_id):
            return Result.fail("社长不能被移除，请先转让社长身份", code=403)

        self.repo.delete_member(club_id, target_user_id)
        self.repo.append_log(club_id, operator_id, "remove_member",
                             "移除 user_id=%s，原因：%s" % (target_user_id, reason))
        return Result.ok({"userId": target_user_id,
                          "memberCount": self.repo.count_members(club_id)}, "成员已移除")

    def leave_club(self, club_id: int, user_id: int) -> Result:
        """成员主动退社：提交即生效，人数同步更新。"""
        if self.repo.find_club(club_id) is None:
            return Result.fail("社团不存在")
        if not self.repo.is_member(club_id, user_id):
            return Result.fail("你不在该社团中")
        if self.repo.is_founder(club_id, user_id):
            return Result.fail("社长需先转让身份再退社")
        self.repo.delete_member(club_id, user_id)
        self.repo.append_log(club_id, user_id, "leave_club", "user_id=%s 主动退社" % user_id)
        return Result.ok({"clubId": club_id,
                          "memberCount": self.repo.count_members(club_id)}, "已退社")
