"""
表现层：命令行菜单。只负责读取输入、调用业务层、打印结果，不写业务规则。
"""
from app.common.result import Result
from app.service.club_service import ClubService


class ClubCLI:

    def __init__(self, service: ClubService = None):
        self.service = service or ClubService()

    @staticmethod
    def _print(result: Result) -> None:
        """统一打印业务返回结果。"""
        tag = "成功" if result.success else "失败"
        print(f"[{tag}] {result.message}")
        if result.data:
            print(f"返回数据：{result.data}")

    def create_club_menu(self, founder_id: int) -> None:
        name = input("请输入社团名称：")
        category = input("请输入社团类别（文体/学术/公益等）：")
        description = input("请输入社团简介：")
        result = self.service.create_club(founder_id, name, description, category)
        self._print(result)

    def apply_join_menu(self, student_id: int) -> None:
        club_id = int(input("请输入要加入的社团编号："))
        reason = input("请输入申请理由：")
        result = self.service.apply_join(student_id, club_id, reason)
        self._print(result)

    def review_menu(self, reviewer_id: int) -> None:
        request_id = int(input("请输入要审批的申请编号："))
        choice = input("是否通过？(y/n)：").strip().lower()
        result = self.service.review_request(reviewer_id, request_id, approve=(choice == "y"))
        self._print(result)
