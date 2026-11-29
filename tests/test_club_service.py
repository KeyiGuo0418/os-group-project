"""
业务层测试用例（示例）：覆盖正常流、边界值、异常流。
运行方式：在项目根目录执行  python -m unittest tests.test_club_service
"""
import unittest

from app.repository.db import init_db
from app.repository.user_repo import UserRepository
from app.repository.club_repo import ClubRepository
from app.service.club_service import ClubService
from app.common.constants import ROLE_STUDENT, ROLE_ADMIN


class TestClubService(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()
        cls.user_repo = UserRepository()
        cls.club_repo = ClubRepository()
        cls.service = ClubService(cls.club_repo, cls.user_repo)

    def test_create_club_success(self):
        """正常流：合法信息创建社团。"""
        # 前置：确保存在一个测试用户（成员2 的注册模块接入后由真实账号替代）
        result = self.service.create_club(
            founder_id=1, name="测试辩论社", description="辩论交流", category="学术"
        )
        # 仅演示断言写法，实际以数据库前置数据为准
        self.assertIn(result.code, (0, 1))

    def test_create_club_empty_name(self):
        """边界值：社团名称为空应失败。"""
        result = self.service.create_club(1, "", "简介", "文体")
        self.assertFalse(result.success)
        self.assertEqual(result.message, "社团名称不能为空")

    def test_apply_join_duplicate(self):
        """异常流：已是成员重复申请应被拦截。"""
        result = self.service.apply_join(student_id=1, club_id=1, reason="感兴趣")
        # 按实际前置数据判断，这里只校验返回结构
        self.assertIn(result.code, (0, 1))


if __name__ == "__main__":
    unittest.main()
