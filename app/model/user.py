"""
用户实体：对应数据库用户表。
"""
from dataclasses import dataclass


@dataclass
class User:
    user_id: int
    username: str
    password: str
    real_name: str
    role: str          # admin / member / student
    student_no: str    # 学号

    @classmethod
    def from_row(cls, row: tuple) -> "User":
        """把数据库查询出的一行记录转成 User 对象。"""
        return cls(
            user_id=row[0],
            username=row[1],
            password=row[2],
            real_name=row[3],
            role=row[4],
            student_no=row[5],
        )
