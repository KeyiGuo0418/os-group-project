"""
程序入口：初始化数据库，启动命令行菜单。
"""
from app.repository.db import init_db
from app.presentation.club_cli import ClubCLI


def main() -> None:
    init_db()
    cli = ClubCLI()

    # 演示用：默认当前登录用户 ID（实际由成员2 的登录模块传入）
    current_user_id = 1

    menu = {
        "1": "创建社团",
        "2": "申请加入社团",
        "3": "审批入社申请",
        "0": "退出",
    }

    while True:
        print("\n===== 社团管理系统 =====")
        for key, label in menu.items():
            print(f"{key}. {label}")
        choice = input("请选择操作：").strip()

        if choice == "1":
            cli.create_club_menu(current_user_id)
        elif choice == "2":
            cli.apply_join_menu(current_user_id)
        elif choice == "3":
            cli.review_menu(current_user_id)
        elif choice == "0":
            print("已退出系统")
            break
        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    main()
