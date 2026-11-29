# 第二位成员交付说明（用户与权限模块）

> 项目：校园社团管理系统 ｜ 技术栈：Python + Flask + SQLite（可切 MySQL）
> 本人负责：系统架构、数据库设计、接口文档、登录注册与权限校验代码、Git 仓库维护。

## 文件清单

| 文件 | 内容 |
| --- | --- |
| `系统设计章节.md` | 可直接粘贴进实验报告第三章：分层架构图、功能模块、ER 图、用户表/社团表/成员表结构、接口文档、权限设计 |
| `app.py` | 可运行的 Flask 登录注册权限模块（注册、登录、退出、当前用户、登录校验、角色校验） |
| `test_api.py` | 接口自测脚本，一键验证全部接口 |

## 运行步骤

```bash
# 1. 安装依赖
pip install flask werkzeug requests

# 2. 启动后端（自动建库 club.db）
python app.py

# 3. 另开一个终端，跑自测
python test_api.py
```

自测已全部通过：注册、重复注册拦截、错误密码拦截、正确登录、获取当前用户、未登录 401、学生访问管理员接口 403、退出登录。

## 接口一览

| 方法 | 路径 | 鉴权 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/register` | 否 | 注册 |
| POST | `/api/login` | 否 | 登录，写入 session |
| GET | `/api/me` | 是 | 获取当前用户 |
| POST | `/api/logout` | 是 | 退出登录 |
| GET | `/api/admin/dashboard` | admin | 仅管理员示例接口 |

## 关键实现点（写报告可引用）

1. **密码不明文存储**：用 `werkzeug.security.generate_password_hash` 加盐哈希，登录用 `check_password_hash` 校验。
2. **登录态**：用 Flask `session` 保存 `user_id / username / role`，无需前端手动带 token（课程作业够用）。
3. **两个装饰器**：`@login_required` 校验登录（401），`@role_required(...)` 校验角色（403），后续社团接口直接套用。
4. **统一响应体**：所有接口返回 `{code, msg, data}`，与接口文档一致，方便第三、四位成员对接。

## 切换到 MySQL（可选）

把 `get_db()` 换成 `pymysql` 连接即可，表结构 SQL 已写在 `系统设计章节.md` 3.2.2 节，字段完全对应，业务代码不用改。

## Git 提交建议

```bash
git switch -c feature/login
# 把本文件夹的 app.py、test_api.py、系统设计章节.md 放入仓库对应目录
git add app.py test_api.py 系统设计章节.md
git commit -m "成员2：完成系统设计文档与登录注册权限模块"
git push origin feature/login
```
推送后在 GitHub 发起 Pull Request 合并到 main。
