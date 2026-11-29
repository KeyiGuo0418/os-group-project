"""
社团业务层：社团创建、入社申请、审批的核心规则与流程编排。
规则判断都在这一层，数据层只负责读写。
"""
from datetime import datetime

from app.common.constants import (
    REQUEST_PENDING, REQUEST_APPROVED, REQUEST_REJECTED, MAX_CLUB_MEMBERS,
)
from app.common.result import Result
from app.model.club import Club
from app.model.join_request import JoinRequest
from app.repository.club_repo import ClubRepository
from app.repository.user_repo import UserRepository


class ClubService:

    def __init__(self, club_repo: ClubRepository = None, user_repo: UserRepository = None):
        self.club_repo = club_repo or ClubRepository()
        self.user_repo = user_repo or UserRepository()

    # ---------- 社团创建 ----------

    def create_club(self, founder_id: int, name: str, description: str, category: str) -> Result:
        """
        创建社团。
        校验规则：
        1. 社团名称不能为空，且不能重名；
        2. 创建人必须是已注册用户；
        3. 类别不能为空。
        """
        # 1. 边界值：名称为空
        name = (name or "").strip()
        if not name:
            return Result.fail("社团名称不能为空")
        if not category or not category.strip():
            return Result.fail("社团类别不能为空")

        # 2. 创建人是否存在
        founder = self.user_repo.find_by_id(founder_id)
        if founder is None:
            return Result.fail("创建人账号不存在，无法创建社团")

        # 3. 重名校验
        if self.club_repo.find_by_name(name) is not None:
            return Result.fail("该社团名称已存在，请更换")

        club = Club(
            club_id=0,
            name=name,
            description=(description or "").strip(),
            founder_id=founder_id,
            category=category.strip(),
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            member_count=1,  # 社长默认计入成员
        )
        club_id = self.club_repo.save(club)

        # 社长加入成员关系表
        self.club_repo.add_member(club_id, founder_id, club.created_at)
        return Result.ok(data={"club_id": club_id}, message="社团创建成功")

    # ---------- 入社申请 ----------

    def apply_join(self, student_id: int, club_id: int, reason: str) -> Result:
        """
        学生提交入社申请。
        校验规则：
        1. 社团存在；
        2. 申请人不是社团成员；
        3. 没有待审批的重复申请；
        4. 社团人数未达上限。
        """
        club = self.club_repo.find_by_id(club_id)
        if club is None:
            return Result.fail("社团不存在")

        student = self.user_repo.find_by_id(student_id)
        if student is None:
            return Result.fail("申请人账号不存在")

        # 已是成员
        if self.club_repo.is_member(club_id, student_id):
            return Result.fail("你已经是该社团成员，无需重复申请")

        # 重复待审批申请
        if self.club_repo.has_pending_request(club_id, student_id):
            return Result.fail("已有待审批的申请，请等待结果")

        # 人数上限
        if club.member_count >= MAX_CLUB_MEMBERS:
            return Result.fail("社团人数已满，无法申请")

        req = JoinRequest(
            request_id=0,
            club_id=club_id,
            student_id=student_id,
            reason=(reason or "").strip(),
            status=REQUEST_PENDING,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        request_id = self.club_repo.save_request(req)
        return Result.ok(data={"request_id": request_id}, message="申请已提交，等待审批")

    # ---------- 审批 ----------

    def review_request(self, reviewer_id: int, request_id: int, approve: bool) -> Result:
        """
        审批入社申请（通过 / 拒绝）。
        校验规则：
        1. 申请存在且处于待审批状态；
        2. 审批人必须是该社团社长或管理员；
        3. 通过时校验人数上限，通过后把申请人加入成员表。
        """
        req = self.club_repo.find_request(request_id)
        if req is None:
            return Result.fail("申请记录不存在")

        if req.status != REQUEST_PENDING:
            return Result.fail("该申请已审批，不能重复操作")

        club = self.club_repo.find_by_id(req.club_id)
        if club is None:
            return Result.fail("所属社团不存在")

        # 权限：社长本人 或 管理员（成员2 的权限校验模块可在此对接）
        reviewer = self.user_repo.find_by_id(reviewer_id)
        if reviewer is None:
            return Result.fail("审批人账号不存在")
        if club.founder_id != reviewer_id and reviewer.role != "admin":
            return Result.fail("只有社长或管理员可以审批入社申请")

        reviewed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if approve:
            # 通过前再查一次人数
            if club.member_count >= MAX_CLUB_MEMBERS:
                return Result.fail("社团人数已满，无法通过")
            if self.club_repo.is_member(req.club_id, req.student_id):
                return Result.fail("申请人已是社团成员")

            self.club_repo.add_member(req.club_id, req.student_id, reviewed_at)
            self.club_repo.update_request_status(request_id, REQUEST_APPROVED, reviewed_at)
            return Result.ok(message="申请已通过，成员已加入社团")

        # 拒绝
        self.club_repo.update_request_status(request_id, REQUEST_REJECTED, reviewed_at)
        return Result.ok(message="申请已拒绝")
