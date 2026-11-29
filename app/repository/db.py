"""
数据库连接与建表：使用 SQLite，数据库文件存放在项目根目录 data/club.db。
"""
import os
import sqlite3

# 项目根目录（app/repository/db.py 向上两级）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "club.db")


def get_connection() -> sqlite3.Connection:
    """获取一个数据库连接，开启外键约束。"""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    """初始化数据表：用户表、社团表、入社申请表、成员关系表。"""
    conn = get_connection()
    cursor = conn.cursor()

    # 用户表（成员2 负责登录注册与权限校验，这里先把表结构留好）
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT NOT NULL UNIQUE,
            password   TEXT NOT NULL,
            real_name  TEXT NOT NULL,
            role       TEXT NOT NULL DEFAULT 'student',
            student_no TEXT NOT NULL UNIQUE
        );
        """
    )

    # 社团表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS clubs (
            club_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL UNIQUE,
            description  TEXT NOT NULL DEFAULT '',
            founder_id   INTEGER NOT NULL,
            category     TEXT NOT NULL DEFAULT '其他',
            created_at   TEXT NOT NULL,
            member_count INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (founder_id) REFERENCES users(user_id)
        );
        """
    )

    # 入社申请表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS join_requests (
            request_id  INTEGER PRIMARY KEY AUTOINCREMENT,
            club_id     INTEGER NOT NULL,
            student_id  INTEGER NOT NULL,
            reason      TEXT NOT NULL DEFAULT '',
            status      TEXT NOT NULL DEFAULT 'pending',
            created_at  TEXT NOT NULL,
            reviewed_at TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (club_id) REFERENCES clubs(club_id),
            FOREIGN KEY (student_id) REFERENCES users(user_id)
        );
        """
    )

    # 社团-成员关系表
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS club_members (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            club_id    INTEGER NOT NULL,
            user_id    INTEGER NOT NULL,
            joined_at  TEXT NOT NULL,
            UNIQUE(club_id, user_id),
            FOREIGN KEY (club_id) REFERENCES clubs(club_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        """
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"数据库已初始化：{DB_PATH}")
