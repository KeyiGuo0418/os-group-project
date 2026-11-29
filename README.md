# 社团管理系统（操作系统与工具链大作业）

## 1. 项目简介
面向高校社团场景的管理系统，支持用户登录注册、社团创建、入社申请与审批、成员管理等核心业务。
本项目使用 **Python 3.11+** 开发，本地数据库使用 Python 自带的 **SQLite**，无需额外安装数据库服务。

## 2. 技术栈
- 语言：Python 3.11+
- 数据库：SQLite（标准库 `sqlite3`）
- 版本控制：Git
- 开发工具：VSCode
- 协作工具：VSCode Live Share（可选）

## 3. 目录结构（分层架构）
```
club-management/
├── app/
│   ├── presentation/      # 表现层：菜单/接口入口，负责接收输入、展示结果
│   ├── service/          # 业务层：核心业务规则与流程编排
│   ├── repository/       # 数据层：数据库读写、SQL 执行
│   ├── model/            # 数据实体：User、Club、JoinRequest 等
│   └── common/           # 公共工具：返回结果、常量、异常
├── tests/                # 测试用例
├── docs/                 # 需求、设计、接口等文档
└── requirements.txt      # 依赖清单
```

## 4. 分层说明（对应报告 3.1 系统架构图）
- **表现层（presentation）**：不写业务规则，只负责把用户输入传给业务层，再把结果打印出来。
- **业务层（service）**：判断「能不能创建社团」「申请是否重复」「审批是否通过」等规则，编排数据层调用。
- **数据层（repository）**：只和 SQLite 打交道，做增删改查，不判断业务对错。
- **model 层**：定义实体对象，统一各层之间传递的数据结构。

## 5. 本地运行
```bash
# 1. 进入项目目录
cd club-management

# 2.（可选）创建虚拟环境
python -m venv .venv
# Windows PowerShell 激活：.venv\Scripts\Activate.ps1

# 3. 安装依赖（本项目目前仅用标准库，requirements 可留空）
pip install -r requirements.txt

# 4. 启动程序
python -m app.main
```

## 6. 测试运行
```bash
python -m unittest tests.test_club_service -v
```

## 7. Git 分支约定
- `main`：主干，可运行版本
- `feature/club-create`：社团创建功能分支
- `feature/join-approve`：入社申请审批功能分支
- 每个功能在独立分支开发，提交后合并回 `main`，分支记录随代码一起提交。

## 8. 成员分工（对应报告 1.2 分工表）
| 成员 | 负责模块 |
|---|---|
| 成员1 | 需求分析、流程图、用例图、模块图、需求文档 |
| 成员2 | 系统架构、数据库设计、接口文档、登录注册与权限校验 |
| 成员3 | 社团创建、入社申请审批核心业务代码、代码规范与评审 |
| 成员4 | 成员管理、信息修改、测试用例、缺陷追踪、辅助筛选导出、报告收尾 |
【feature/join-approve】入社申请审批模块：实现申请提交、审核状态修改功能
