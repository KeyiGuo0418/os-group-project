# -*- coding: utf-8 -*-
"""
生成第三位成员的「编码实现」章节 Word 文档。
对应报告第 4 章：编码实现与版本控制（社团创建、入社申请审批核心业务）。
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

OUT = r"E:\club-management\docs\编码实现章节_社团创建与入社审批.docx"

doc = Document()

# 页面设置 A4，边距 2.5cm
sec = doc.sections[0]
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)

# 正文默认样式
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def set_run_font(run, cn="宋体", en="Times New Roman", size=12, bold=False, color=(0, 0, 0)):
    run.font.name = en
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)


def add_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_run_font(r, cn="黑体", size=18, bold=True)
    p.paragraph_format.space_after = Pt(18)
    return p


def add_h1(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, cn="黑体", size=16, bold=True)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    return p


def add_h2(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, cn="黑体", size=14, bold=True)
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    return p


def add_h3(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_run_font(r, cn="黑体", size=12, bold=True)
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_body(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_run_font(r, size=12)
    return p


def add_code(code_text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.left_indent = Cm(0.5)
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
    r.font.size = Pt(10.5)
    return p


# ============ 正文 ============
add_title("编码实现与版本控制")

add_body("本章节由第三位成员完成，主要实现社团管理系统中的两项核心业务：社团创建、入社申请与审批。"
         "开发语言为 Python 3.11，本地数据库采用 Python 标准库自带的 SQLite，版本控制使用 Git，"
         "代码按表现层、业务层、数据层三层结构组织，并在独立功能分支上开发后合并回主干。")

# 4.1 核心技术难点及解决方案
add_h1("4.1 核心技术难点及解决方案")

add_h2("4.1.1 三层分层职责划分")
add_body("系统按表现层、业务层、数据层进行分层，各层职责单一，避免业务规则散落在界面代码或 SQL 语句中。"
         "表现层负责读取用户输入并展示结果；业务层负责判断业务规则、编排数据层调用；数据层只与 SQLite 打交道，"
         "完成增删改查，不判断业务对错；实体层（model）定义各层之间传递的数据结构。")
add_body("这样划分的好处是：后续更换命令行界面为网页界面时，只需修改表现层，业务规则与数据访问代码可以保持不变；"
         "测试时也可以直接针对业务层方法构造用例，不必依赖界面操作。")

add_h2("4.1.2 边界值与异常情况处理")
add_body("评分标准要求核心流程跑通，且输入为空、账号重复、重复申请等边界和异常情况有明确处理。"
         "本系统在业务层对每一项操作都设置了前置校验，并通过统一的 Result 返回结构向表现层反馈成功或失败原因：")
add_code("""# 统一返回结果结构
class Result:
    code: int          # 0 成功，非 0 失败
    message: str       # 提示信息
    data: Any          # 业务数据

    @staticmethod
    def ok(data=None, message="操作成功"): ...
    @staticmethod
    def fail(message, code=1): ...""")
add_body("涉及的主要校验包括：社团名称与类别不能为空、社团名称不可重名、创建人账号必须存在；"
         "入社申请前校验社团存在、申请人存在、申请人不是已成员、不存在待审批的重复申请、社团人数未达上限；"
         "审批前校验申请存在且处于待审批状态、审批人具备社长或管理员权限。")

add_h2("4.1.3 权限与状态校验")
add_body("入社审批属于受限操作，只有社团社长或系统管理员可以执行。业务层在审批前先查询申请人与社团信息，"
         "比对社团社长标识与当前审批人标识，并额外判断审批人角色是否为管理员，不满足条件则返回明确的权限提示，"
         "避免普通学生越权审批。申请状态使用常量统一管理，分为待审批、已通过、已拒绝三种，"
         "防止代码中出现含义不一致的状态字符串。")

# 4.2 核心模块编码实现
add_h1("4.2 核心模块编码实现")

add_h2("4.2.1 社团创建模块")
add_body("社团创建由业务层方法 create_club 完成。方法接收创建人标识、社团名称、简介和类别，"
         "先对名称与类别做去空校验，再查询创建人是否存在、名称是否重名，校验通过后构造社团实体并写入数据库，"
         "同时将社长默认计入成员关系表，成员人数初始化为 1。核心流程如下：")
add_code("""def create_club(self, founder_id, name, description, category):
    name = (name or "").strip()
    if not name:
        return Result.fail("社团名称不能为空")
    if not category or not category.strip():
        return Result.fail("社团类别不能为空")

    founder = self.user_repo.find_by_id(founder_id)
    if founder is None:
        return Result.fail("创建人账号不存在，无法创建社团")

    if self.club_repo.find_by_name(name) is not None:
        return Result.fail("该社团名称已存在，请更换")

    club = Club(
        club_id=0, name=name,
        description=(description or "").strip(),
        founder_id=founder_id, category=category.strip(),
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        member_count=1,
    )
    club_id = self.club_repo.save(club)
    self.club_repo.add_member(club_id, founder_id, club.created_at)
    return Result.ok(data={"club_id": club_id}, message="社团创建成功")""")

add_h2("4.2.2 入社申请模块")
add_body("入社申请由 apply_join 方法完成。方法接收申请人标识、社团标识和申请理由，"
         "依次校验社团是否存在、申请人是否存在、是否已是成员、是否已有待审批申请、人数是否达到上限，"
         "全部通过后构造待审批申请记录写入数据库。核心流程如下：")
add_code("""def apply_join(self, student_id, club_id, reason):
    club = self.club_repo.find_by_id(club_id)
    if club is None:
        return Result.fail("社团不存在")

    student = self.user_repo.find_by_id(student_id)
    if student is None:
        return Result.fail("申请人账号不存在")

    if self.club_repo.is_member(club_id, student_id):
        return Result.fail("你已经是该社团成员，无需重复申请")

    if self.club_repo.has_pending_request(club_id, student_id):
        return Result.fail("已有待审批的申请，请等待结果")

    if club.member_count >= MAX_CLUB_MEMBERS:
        return Result.fail("社团人数已满，无法申请")

    req = JoinRequest(
        request_id=0, club_id=club_id, student_id=student_id,
        reason=(reason or "").strip(), status=REQUEST_PENDING,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )
    request_id = self.club_repo.save_request(req)
    return Result.ok(data={"request_id": request_id}, message="申请已提交，等待审批")""")

add_h2("4.2.3 申请审批模块")
add_body("审批由 review_request 方法完成，支持通过与拒绝两种操作。方法先校验申请记录存在且处于待审批状态，"
         "再校验审批人是否为社长或管理员；选择通过时，再次检查人数上限与是否已是成员，"
         "通过后把申请人加入成员关系表，并把申请状态更新为已通过；选择拒绝时，仅更新申请状态与审批时间。核心流程如下：")
add_code("""def review_request(self, reviewer_id, request_id, approve):
    req = self.club_repo.find_request(request_id)
    if req is None:
        return Result.fail("申请记录不存在")
    if req.status != REQUEST_PENDING:
        return Result.fail("该申请已审批，不能重复操作")

    club = self.club_repo.find_by_id(req.club_id)
    if club is None:
        return Result.fail("所属社团不存在")

    reviewer = self.user_repo.find_by_id(reviewer_id)
    if reviewer is None:
        return Result.fail("审批人账号不存在")
    if club.founder_id != reviewer_id and reviewer.role != "admin":
        return Result.fail("只有社长或管理员可以审批入社申请")

    reviewed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if approve:
        if club.member_count >= MAX_CLUB_MEMBERS:
            return Result.fail("社团人数已满，无法通过")
        if self.club_repo.is_member(req.club_id, req.student_id):
            return Result.fail("申请人已是社团成员")
        self.club_repo.add_member(req.club_id, req.student_id, reviewed_at)
        self.club_repo.update_request_status(request_id, REQUEST_APPROVED, reviewed_at)
        return Result.ok(message="申请已通过，成员已加入社团")

    self.club_repo.update_request_status(request_id, REQUEST_REJECTED, reviewed_at)
    return Result.ok(message="申请已拒绝")""")

# 4.3 版本控制与分支管理
add_h1("4.3 版本控制与分支管理")

add_h2("4.3.1 分支约定")
add_body("项目使用 Git 进行版本控制，主干为 main，可运行版本始终保留在主干。"
         "两项核心业务分别在独立功能分支上开发，开发完成后合并回主干，分支记录随代码一并提交到远程仓库：")

# 表格
table = doc.add_table(rows=4, cols=2)
table.style = "Table Grid"
table.autofit = True
hdr = table.rows[0].cells
hdr[0].text = "分支名称"
hdr[1].text = "对应功能"
rows_data = [
    ("main", "主干分支，合并后的可运行版本"),
    ("feature/club-create", "社团创建功能分支"),
    ("feature/join-approve", "入社申请与审批功能分支"),
]
for i, (a, b) in enumerate(rows_data, start=1):
    table.rows[i].cells[0].text = a
    table.rows[i].cells[1].text = b

for row in table.rows:
    for cell in row.cells:
        for p in cell.paragraphs:
            for r in p.runs:
                set_run_font(r, size=10.5)

add_h2("4.3.2 提交规范")
add_body("提交信息按功能类型前缀编写，便于在提交历史中区分新增功能、合并与修复，"
         "示例提交信息为：feat 开头表示新增功能，merge 开头表示分支合并。"
         "每个功能在独立分支上完成若干次提交，再通过合并方式回到主干，保证主干历史能够看出功能开发与合并的完整过程。")

# 4.4 代码规范说明
add_h1("4.4 代码规范说明")

add_h2("4.4.1 命名规范")
add_body("类名采用大驼峰命名，如 ClubService、ClubRepository、JoinRequest；"
         "方法名与变量名采用小写下划线命名，如 create_club、apply_join、member_count；"
         "常量名全部大写并以下划线分隔，如 REQUEST_PENDING、MAX_CLUB_MEMBERS；"
         "文件名与目录名使用小写英文，分层目录统一为 presentation、service、repository、model、common。")

add_h2("4.4.2 注释与结构规范")
add_body("每个类与公共方法在文档字符串中说明职责、参数含义与返回结果；关键校验步骤在代码旁补充行内注释，"
         "说明判断目的。业务规则集中在业务层，数据层方法只做数据库读写，不在 SQL 层判断业务对错；"
         "跨层传递的数据通过实体对象封装，避免散落的元组或字典在各层之间传递。")

add_h2("4.4.3 测试覆盖")
add_body("针对业务层编写了基础测试用例，覆盖正常流程、边界值与异常流："
         "包括合法信息创建社团、社团名称为空时被拦截、已是成员重复申请被拦截等场景。"
         "测试与业务代码分离存放在 tests 目录，可通过单元测试命令统一执行，作为后续功能迭代的回归检查依据。")

doc.save(OUT)
print("已生成：", OUT)
