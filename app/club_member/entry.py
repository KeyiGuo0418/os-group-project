# -*- coding: utf-8 -*-
"""社团成员管理模块的独立启动入口。

项目根目录执行：python -m app.club_member.entry
若组里已统一入口，可由成员二在 app/app.py 末尾加两行注册本模块蓝图。
"""
from app.app import app
from app.club_member.member_bp import member_bp

app.register_blueprint(member_bp)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
