"""
入社申请实体：对应数据库入社申请表。
"""
from dataclasses import dataclass


@dataclass
class JoinRequest:
    request_id: int
    club_id: int
    student_id: int       # 申请人用户 ID
    reason: str           # 申请理由
    status: str           # pending / approved / rejected
    created_at: str
    reviewed_at: str = "" # 审批时间，未审批为空

    @classmethod
    def from_row(cls, row: tuple) -> "JoinRequest":
        return cls(
            request_id=row[0],
            club_id=row[1],
            student_id=row[2],
            reason=row[3],
            status=row[4],
            created_at=row[5],
            reviewed_at=row[6] if len(row) > 6 else "",
        )
