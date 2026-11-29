"""
社团实体：对应数据库社团表。
"""
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Club:
    club_id: int
    name: str
    description: str
    founder_id: int        # 创建人（社长）用户 ID
    category: str          # 社团类别，如：文体、学术、公益
    created_at: str        # 成立时间
    member_count: int = 0  # 成员人数，冗余字段方便展示

    @classmethod
    def from_row(cls, row: tuple) -> "Club":
        return cls(
            club_id=row[0],
            name=row[1],
            description=row[2],
            founder_id=row[3],
            category=row[4],
            created_at=row[5],
            member_count=row[6] if len(row) > 6 else 0,
        )
