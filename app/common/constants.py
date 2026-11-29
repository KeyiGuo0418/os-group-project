"""
全局常量：角色身份、申请状态等枚举值统一在这里定义，避免代码里写死字符串。
"""

# 用户角色
ROLE_ADMIN = "admin"        # 管理员
ROLE_MEMBER = "member"      # 社团成员
ROLE_STUDENT = "student"    # 普通学生

# 入社申请状态
REQUEST_PENDING = "pending"    # 待审批
REQUEST_APPROVED = "approved"   # 已通过
REQUEST_REJECTED = "rejected"   # 已拒绝

# 社团人数上限（示例值，可按需求调整）
MAX_CLUB_MEMBERS = 200
