# -*- coding: utf-8 -*-
"""成员四模块测试：成员名单、越权拦截、移除同步人数、信息修改、筛选与导出。

运行：项目根目录执行  python -m unittest tests.test_member_module -v
"""
import os
import shutil
import tempfile
import unittest

from flask import Flask

from app.repository import db as db_module
from app.repository.db import init_db
from app.club_member.query_repo import ClubQueryRepository
from app.club_member.member_repo import MemberRepository
from app.club_member.manage_service import ClubManageService
from app.club_member.member_service import MemberService


def prepare_database():
    """每个用例独立建库，避免数据相互影响。"""
    tmpdir = tempfile.mkdtemp()
    db_module.DATA_DIR = tmpdir
    db_module.DB_PATH = os.path.join(tmpdir, "test_club.db")
    init_db()
    conn = db_module.get_connection()
    conn.executemany(
        "INSERT INTO users (username, password, real_name, role, student_no) VALUES (?,?,?,?,?)",
        [("admin", "x", "管理员", "admin", "2416000001"),
         ("leader01", "x", "李社长", "member", "2416000002"),
         ("student01", "x", "王同学", "student", "2416000003"),
         ("user02", "x", "赵同学", "student", "2416000004")])
    conn.executemany(
        "INSERT INTO clubs (name, description, founder_id, category, created_at, member_count) "
        "VALUES (?,?,?,?,?,?)",
        [("摄影协会", "校园摄影交流", 2, "文艺", "2026-09-01 10:00:00", 2),
         ("算法兴趣组", "每周算法讨论", 2, "学术", "2026-09-02 10:00:00", 5),
         ("篮球社", "周末约球", 2, "体育", "2026-09-03 10:00:00", 20)])
    conn.executemany(
        "INSERT INTO club_members (club_id, user_id, joined_at) VALUES (?,?,?)",
        [(1, 2, "2026-09-01 10:05:00"), (1, 3, "2026-09-01 10:10:00"),
         (2, 2, "2026-09-02 10:05:00"), (2, 4, "2026-09-02 10:10:00")])
    conn.commit()
    conn.close()
    return tmpdir


class MemberModuleTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = prepare_database()
        self.member_service = MemberService(MemberRepository())
        self.manage_service = ClubManageService(MemberRepository(), ClubQueryRepository())

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    # ---------- 成员名单 ----------

    def test_list_members_for_founder(self):
        result = self.member_service.list_members(1, 2, "member")
        self.assertTrue(result.success)
        self.assertEqual(result.data["total"], 2)
        self.assertTrue(result.data["items"][0]["isFounder"])

    def test_other_club_member_denied(self):
        result = self.member_service.list_members(1, 4, "student")  # user4 只在社团 2
        self.assertEqual(result.code, 403)

    def test_non_member_denied(self):
        result = self.member_service.list_members(3, 4, "student")
        self.assertEqual(result.code, 403)

    def test_club_not_exists(self):
        self.assertFalse(self.member_service.list_members(99, 1, "admin").success)

    # ---------- 移除成员 ----------

    def test_remove_member_sync_count(self):
        result = self.member_service.remove_member(1, 2, "member", 3, "长期未参与活动")
        self.assertTrue(result.success)
        self.assertEqual(result.data["memberCount"], 1)
        self.assertEqual(len(MemberRepository().find_logs(1, "remove_member")), 1)

    def test_remove_requires_reason(self):
        self.assertFalse(self.member_service.remove_member(1, 2, "member", 3, "").success)

    def test_remove_founder_rejected(self):
        result = self.member_service.remove_member(1, 2, "member", 2, "测试")
        self.assertEqual(result.code, 403)

    def test_cross_club_remove_denied(self):
        result = self.member_service.remove_member(2, 4, "student", 2, "越权测试")
        self.assertEqual(result.code, 403)

    # ---------- 退社 ----------

    def test_leave_club(self):
        result = self.member_service.leave_club(1, 3)
        self.assertTrue(result.success)
        self.assertEqual(result.data["memberCount"], 1)

    def test_leave_without_membership(self):
        self.assertFalse(self.member_service.leave_club(2, 3).success)

    # ---------- 信息修改 ----------

    def test_edit_description_records_detail(self):
        result = self.manage_service.update_club(1, 2, "member", {"description": "摄影交流与后期分享"})
        self.assertTrue(result.success)
        self.assertEqual(result.data["changedFields"], ["description"])
        log = MemberRepository().find_logs(1, "update_club")[0]
        self.assertIn("校园摄影交流 -> 摄影交流与后期分享", log["detail"])

    def test_leader_cannot_edit_name(self):
        result = self.manage_service.update_club(1, 2, "member", {"name": "新名字"})
        self.assertEqual(result.code, 403)

    def test_admin_can_edit_category(self):
        self.assertTrue(self.manage_service.update_club(1, 1, "admin", {"category": "文体"}).success)

    def test_unknown_field_rejected(self):
        self.assertFalse(
            self.manage_service.update_club(1, 2, "member", {"founder_id": 4}).success)

    # ---------- 筛选与导出 ----------

    def test_filter_category_and_clear(self):
        self.assertEqual(self.manage_service.filter_clubs({"category": "文艺"}).data["total"], 1)
        self.assertEqual(self.manage_service.filter_clubs({"category": ""}).data["total"], 3)

    def test_filter_member_range(self):
        self.assertEqual(self.manage_service.filter_clubs({"min_members": "4"}).data["total"], 2)
        self.assertFalse(
            self.manage_service.filter_clubs({"min_members": "20", "max_members": "10"}).success)

    def test_export_has_bom_and_operator(self):
        result = self.manage_service.export_csv({}, 1)
        self.assertTrue(result.success)
        self.assertTrue(result.data["content"].startswith("\ufeff"))
        self.assertIn("社团名称", result.data["content"])
        self.assertIn("操作人", result.data["content"])

    def test_export_empty_returns_error(self):
        self.assertFalse(self.manage_service.export_csv({"category": "不存在"}, 1).success)


class MemberApiTest(unittest.TestCase):
    """接口冒烟测试：登录态、越权与响应结构。"""

    @classmethod
    def setUpClass(cls):
        from app.club_member.member_bp import member_bp
        cls.app = Flask(__name__)
        cls.app.secret_key = "test"
        cls.app.register_blueprint(member_bp)
        cls.client = cls.app.test_client()

    def setUp(self):
        self.tmpdir = prepare_database()

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)
        with self.client.session_transaction() as sess:
            sess.clear()

    def _login(self, role, user_id=1):
        with self.client.session_transaction() as sess:
            sess["user_id"] = user_id
            sess["role"] = role

    def test_not_logged_in_returns_401(self):
        resp = self.client.get("/api/clubs")
        self.assertEqual(resp.status_code, 401)

    def test_logged_in_filter(self):
        self._login("student")
        resp = self.client.get("/api/clubs?category=文艺")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["code"], 0)

    def test_members_endpoint(self):
        self._login("admin")
        resp = self.client.get("/api/clubs/1/members")
        self.assertEqual(resp.get_json()["data"]["total"], 2)

    def test_delete_requires_reason(self):
        self._login("admin")
        resp = self.client.delete("/api/clubs/1/members/3")
        self.assertEqual(resp.status_code, 400)

    def test_export_endpoint_returns_file(self):
        self._login("admin")
        resp = self.client.get("/api/clubs/export")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.data.startswith(b"\xef\xbb\xbf"))
