"""
公共返回结果：统一各层返回给表现层的结构。
code: 0 表示成功，非 0 表示失败；message 为提示信息；data 为业务数据。
"""
from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Result:
    code: int
    message: str
    data: Optional[Any] = None

    @property
    def success(self) -> bool:
        return self.code == 0

    @staticmethod
    def ok(data: Any = None, message: str = "操作成功") -> "Result":
        return Result(code=0, message=message, data=data)

    @staticmethod
    def fail(message: str, code: int = 1) -> "Result":
        return Result(code=code, message=message, data=None)
