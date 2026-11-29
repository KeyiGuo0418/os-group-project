"""
登录权限模块自测脚本（无需前端，直接验证接口）
运行：先启动 app.py，再执行 python test_api.py
依赖：pip install requests
"""
import requests

BASE = "http://127.0.0.1:5000"


def main():
    # 1. 注册
    r = requests.post(f"{BASE}/api/register", json={
        "username": "zhangsan",
        "password": "123456",
        "real_name": "张三",
        "phone": "13800000000",
    })
    print("注册：", r.json())

    # 2. 重复注册应报错
    r = requests.post(f"{BASE}/api/register", json={
        "username": "zhangsan", "password": "123456"
    })
    print("重复注册：", r.json())

    # 3. 错误密码登录
    r = requests.post(f"{BASE}/api/login", json={
        "username": "zhangsan", "password": "wrong"
    })
    print("错误密码登录：", r.json())

    # 4. 正确登录（带 session）
    s = requests.Session()
    r = s.post(f"{BASE}/api/login", json={
        "username": "zhangsan", "password": "123456"
    })
    print("正确登录：", r.json())

    # 5. 获取当前用户
    r = s.get(f"{BASE}/api/me")
    print("当前用户：", r.json())

    # 6. 未登录访问 /api/me 应 401
    r = requests.get(f"{BASE}/api/me")
    print("未登录访问：", r.json())

    # 7. 普通学生访问管理员接口应 403
    r = s.get(f"{BASE}/api/admin/dashboard")
    print("学生访问管理员接口：", r.status_code, r.json())

    # 8. 退出登录
    r = s.post(f"{BASE}/api/logout")
    print("退出：", r.json())


if __name__ == "__main__":
    main()
