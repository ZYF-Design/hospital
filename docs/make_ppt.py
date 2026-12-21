# -*- coding: utf-8 -*-
"""生成答辩 PPT（≤15 页）：医院门诊预约挂号系统"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "医院门诊预约挂号系统-答辩.pptx")

PRIMARY = RGBColor(0x16, 0x77, 0xFF)
PRIMARY_D = RGBColor(0x0E, 0x5F, 0xD8)
DARK = RGBColor(0x11, 0x1C, 0x33)
TEXT = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x6B, 0x72, 0x80)
LIGHT = RGBColor(0xF5, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL = RGBColor(0x13, 0xC2, 0xC2)
ORANGE = RGBColor(0xD9, 0x77, 0x06)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
BORDER = RGBColor(0xE5, 0xE7, 0xEB)

FONT = "微软雅黑"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = 13.333, 7.5


def slide():
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, lw=1.25):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(lw)
    sp.shadow.inherit = False
    if sp.has_text_frame:
        sp.text_frame.word_wrap = True
    return sp


def text(s, x, y, w, h, content, size=16, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line_spacing=1.25, space_after=4):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = content if isinstance(content, list) else [content]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
    return tb


def header(s, title, kicker=""):
    rect(s, 0, 0, SW, 0.06, fill=PRIMARY, shape=MSO_SHAPE.RECTANGLE)
    if kicker:
        text(s, 0.75, 0.42, 11, 0.3, kicker, size=12, color=PRIMARY, bold=True)
    text(s, 0.75, 0.66, 11.8, 0.6, title, size=27, bold=True, color=DARK)
    rect(s, 0.78, 1.34, 0.62, 0.05, fill=PRIMARY, shape=MSO_SHAPE.RECTANGLE)


def footer(s, idx, total=14):
    rect(s, 0, SH - 0.5, SW, 0.5, fill=LIGHT, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.75, SH - 0.44, 8, 0.32, "医院门诊预约挂号系统 ｜ 企业应用开发实训 · 选题 22",
         size=10.5, color=GRAY)
    text(s, SW - 1.6, SH - 0.44, 1.0, 0.32, "%d / %d" % (idx, total), size=10.5, color=GRAY, align=PP_ALIGN.RIGHT)


def bullets(s, x, y, w, items, size=14.5, gap=0.04):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(4.6))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        p.line_spacing = 1.3
        if isinstance(it, tuple):
            head, body = it
            r1 = p.add_run(); r1.text = "▸ " + head
            r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = DARK; r1.font.name = FONT
            r2 = p.add_run(); r2.text = "　" + body
            r2.font.size = Pt(size - 1); r2.font.color.rgb = GRAY; r2.font.name = FONT
        else:
            r = p.add_run(); r.text = "▸ " + it
            r.font.size = Pt(size); r.font.color.rgb = TEXT; r.font.name = FONT


def table(s, x, y, w, rows, col_w=None, header_fill=PRIMARY, size=12, row_h=0.36):
    nr, nc = len(rows), len(rows[0])
    shape = s.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    tbl = shape.table
    if col_w:
        total = sum(col_w)
        for i, cw in enumerate(col_w):
            tbl.columns[i].width = Emu(int(Inches(w) * cw / total))
    for r in range(nr):
        tbl.rows[r].height = Inches(row_h)
        for c in range(nc):
            cell = tbl.cell(r, c)
            cell.text = ""
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            run = p.add_run(); run.text = str(rows[r][c])
            run.font.size = Pt(size)
            run.font.name = FONT
            if r == 0:
                run.font.bold = True
                run.font.color.rgb = WHITE
                cell.fill.solid(); cell.fill.fore_color.rgb = header_fill
            else:
                run.font.color.rgb = TEXT
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else RGBColor(0xFA, 0xFB, 0xFC)
    return tbl


def pic(s, path, x, y, w):
    p = os.path.join(BASE, path.replace("/", os.sep))
    if os.path.exists(p):
        s.shapes.add_picture(p, Inches(x), Inches(y), width=Inches(w))
    else:
        text(s, x, y, w, 0.4, "[缺图] " + path, size=11, color=ORANGE)


# ======================= 1 封面 =======================
s = slide()
rect(s, 0, 0, SW, SH, fill=DARK, shape=MSO_SHAPE.RECTANGLE)
rect(s, 0, 0, 0.14, SH, fill=PRIMARY, shape=MSO_SHAPE.RECTANGLE)
text(s, 1.1, 1.55, 10, 0.4, "企业应用开发实训 · 项目答辩", size=15, color=RGBColor(0x8F, 0xB4, 0xEA), bold=True)
text(s, 1.05, 2.05, 11, 1.0, "医院门诊预约挂号系统", size=48, bold=True, color=WHITE)
text(s, 1.1, 3.15, 10.5, 0.6, "选题 22 ｜ 预约管理 ｜ ★★★ ｜ 3 人组", size=19, color=RGBColor(0xC7, 0xD6, 0xEE))
rect(s, 1.12, 3.95, 3.2, 0.04, fill=PRIMARY, shape=MSO_SHAPE.RECTANGLE)
text(s, 1.1, 4.3, 9, 1.6,
     ["实训班级：软件技术 2502 班　　组号：第 16 组",
      "小组成员：章钧（后端/数据库）、李昌奕（前端 JSP）、杨旺（测试/文档）",
      "指导教师：严丹　　答辩时间：2027 年 1 月 7 日"],
     size=14, color=RGBColor(0xC7, 0xD6, 0xEE), line_spacing=1.5)
text(s, 1.1, 6.5, 10, 0.4, "技术栈：JDK 17 + Servlet 6.0(jakarta) + Tomcat 10.1 + MySQL 8.0 + JSP/JSTL 3.0 + JDBC/HikariCP + Maven",
     size=12, color=RGBColor(0x8F, 0xB4, 0xEA))

# ======================= 2 项目概览 =======================
s = slide(); header(s, "项目概览", "ONE LOOK")
cards = [("6", "业务模块", "科室医生 / 号源 / 挂号\n接诊处方 / 收费 / 统计", PRIMARY),
         ("12", "数据表", "全部 InnoDB + utf8mb4\n6 个唯一索引保证一致性", TEAL),
         ("52", "Java 类", "controller / service / dao\nentity / util / filter / listener", ORANGE),
         ("30", "测试用例", "20 条单元 + 10 条集成\n全部通过", GREEN)]
for i, (num, label, desc, color) in enumerate(cards):
    x = 0.75 + i * 3.05
    rect(s, x, 1.75, 2.8, 2.1, fill=WHITE, line=BORDER)
    rect(s, x, 1.75, 0.08, 2.1, fill=color, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.25, 1.88, 2.4, 0.7, num, size=40, bold=True, color=color)
    text(s, x + 0.25, 2.55, 2.4, 0.3, label, size=15, bold=True, color=DARK)
    text(s, x + 0.25, 2.95, 2.45, 0.85, desc, size=11, color=GRAY, line_spacing=1.3)

text(s, 0.78, 4.2, 11.8, 0.4, "一句话说清这个系统", size=15, bold=True, color=DARK)
rect(s, 0.75, 4.62, 11.85, 1.35, fill=RGBColor(0xE8, 0xF1, 0xFF))
text(s, 0.95, 4.74, 11.5, 1.15,
     "把「号」当成有限库存来做：号源逐条落库、状态可追踪、扣号用数据库条件更新完成，"
     "保证并发下不超卖；围绕一条状态链（已预约→已就诊→已完成，岔路：已取消/爽约）把挂号、接诊、开方、收费串成闭环。",
     size=14.5, color=RGBColor(0x0E, 0x4A, 0xA6), line_spacing=1.45)
text(s, 0.78, 6.2, 11.8, 0.4, "选题理由：核心矛盾具体（号源不能超卖），能自然覆盖八项基础能力，不靠堆页面凑工作量。",
     size=12, color=GRAY)
footer(s, 2)

# ======================= 3 角色与用例 =======================
s = slide(); header(s, "需求：三类角色，权限互不越权", "REQUIREMENT")
roles = [("患者", "PATIENT", ["浏览科室与医生", "查询号源并挂号", "取消预约 / 我的预约", "维护就诊人档案"], PRIMARY),
         ("医生", "DOCTOR", ["当日候诊列表", "接诊（状态流转）", "书写病历", "开处方（主从表）"], TEAL),
         ("挂号员/管理员", "ADMIN", ["科室与医生维护", "排班与号源生成/停诊", "收费与发票", "统计看板与导出"], ORANGE)]
for i, (name, code, items, color) in enumerate(roles):
    x = 0.75 + i * 2.75
    rect(s, x, 1.72, 2.5, 4.05, fill=WHITE, line=BORDER)
    rect(s, x, 1.72, 2.5, 0.62, fill=color)
    text(s, x + 0.16, 1.8, 2.2, 0.3, name, size=15, bold=True, color=WHITE)
    text(s, x + 0.16, 2.08, 2.2, 0.25, code, size=9.5, color=WHITE)
    text(s, x + 0.16, 2.48, 2.2, 3.1, ["· " + it for it in items], size=12, color=TEXT, line_spacing=1.6)

pic(s, "figs/fig2-1_usecase.png", 8.7, 1.75, 4.35)
rect(s, 9.6, 6.35, 3.1, 0.55, fill=RGBColor(0xE8, 0xF1, 0xFF))
text(s, 9.7, 6.44, 3.0, 0.4, "图 2.1 系统用例图（详见设计文档）", size=10.5, color=PRIMARY_D)
footer(s, 3)

# ======================= 4 功能模块 =======================
s = slide(); header(s, "六个业务模块，各有主责", "MODULES")
mods = [("① 科室与医生", "科室树（parent_id 自关联）\n医生档案 + 头像上传", PRIMARY),
        ("② 号源管理", "排班即放号：事务内生成 N 个号\n停诊/恢复/号源明细", TEAL),
        ("③ 预约挂号", "选号 + 选就诊人\nCAS 扣号 + 生成挂号费账单", ORANGE),
        ("④ 就诊与处方", "接诊推进状态并建病历\n处方主从表，金额服务端算", GREEN),
        ("⑤ 收费", "挂号费/处方费统一缴费\n发票号 + 退费联动", PRIMARY_D),
        ("⑥ 统计", "ECharts 三图 + 5 个指标卡\n挂号明细 CSV 导出", GRAY)]
for i, (title, desc, color) in enumerate(mods):
    r, c = divmod(i, 3)
    x = 0.75 + c * 4.05
    y = 1.75 + r * 2.25
    rect(s, x, y, 3.8, 1.95, fill=WHITE, line=BORDER)
    rect(s, x, y, 3.8, 0.08, fill=color, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.22, y + 0.22, 3.3, 0.35, title, size=16, bold=True, color=DARK)
    text(s, x + 0.22, y + 0.72, 3.4, 1.1, desc, size=12, color=GRAY, line_spacing=1.4)
text(s, 0.78, 6.42, 11.8, 0.4,
     "八项基础能力分布：用户权限① / 分页查询②④ / CRUD① / 上传① / 状态流转与事务③④⑤ / 统计导出⑥ / 监听器全局 / 测试部署全局",
     size=11.5, color=GRAY)
footer(s, 4)

# ======================= 5 技术架构 =======================
s = slide(); header(s, "技术架构：MVC 三层 + 横切组件", "ARCHITECTURE")
pic(s, "figs/fig3-1_arch.png", 0.75, 1.7, 7.6)
bullets(s, 8.7, 1.85, 4.0, [
    ("Controller", "只取参、调 Service、转发；BaseServlet 按方法名分发，避免类爆炸"),
    ("Service", "事务边界在这里；业务规则与校验集中"),
    ("DAO", "只写 SQL；全部 PreparedStatement 预编译"),
    ("JSP", "只做展示；列表统一 c:forEach，无业务脚本"),
], size=13)
rect(s, 8.7, 5.3, 3.9, 1.15, fill=RGBColor(0xF6, 0xFF, 0xFF), line=TEAL)
text(s, 8.85, 5.4, 3.6, 0.95,
     "横切：EncodingFilter（UTF-8）、AuthFilter（登录+角色）、AppContextListener（连接池+定时爽约）、OnlineCountListener（在线人数）",
     size=10.5, color=TEXT, line_spacing=1.35)
footer(s, 5)

# ======================= 6 数据库 =======================
s = slide(); header(s, "数据库：12 张表，索引是设计的一部分", "DATABASE")
rows = [["分组", "表", "作用"],
        ["账号与基础", "t_user / t_department / t_doctor", "三角色账号、科室树、医生档案"],
        ["号源主干", "t_schedule / t_slot", "排班与逐号记录（status + version）"],
        ["就诊人", "t_patient", "实名档案与账号分离，一对多"],
        ["业务主表", "t_appointment", "预约单，状态链与唯一索引"],
        ["诊疗", "t_medical_record / t_prescription / t_prescription_item", "病历、处方主表与明细"],
        ["费用与日志", "t_bill / t_login_log", "挂号费/处方费缴费、登录留痕"]]
table(s, 0.75, 1.72, 7.5, rows, col_w=[1.2, 3.0, 2.8], size=11.5, row_h=0.52)

text(s, 8.6, 1.72, 4.1, 0.35, "三个必须有的索引", size=15, bold=True, color=DARK)
idx = [("uk_sched(doctor_id, work_date, period)", "防止同一医生同一天同一时段被排两次班——否则点两次「新增排班」就出双份号源"),
       ("uk_slot(schedule_id, seq_no)", "防止同一班次生成重复号序"),
       ("uk_appt_slot(slot_id)", "并发控制的最后一道闸：一个号只能被一张单占用")]
y = 2.15
for i, (name, why) in enumerate(idx):
    rect(s, 8.6, y, 4.1, 1.4, fill=WHITE, line=BORDER)
    rect(s, 8.6, y, 0.07, 1.4, fill=PRIMARY, shape=MSO_SHAPE.RECTANGLE)
    text(s, 8.78, y + 0.1, 3.8, 0.32, name, size=11.5, bold=True, color=PRIMARY_D)
    text(s, 8.78, y + 0.45, 3.8, 0.85, why, size=10.5, color=GRAY, line_spacing=1.3)
    y += 1.52
footer(s, 6)

# ======================= 7 难点一：不超卖 =======================
s = slide(); header(s, "难点一：号源为什么不会超卖", "CORE · 1")
gates = [("第一道 · 应用层", "先查 status = 0", "挡掉 99% 的重复点击，给友好提示；不承担正确性", GRAY),
         ("第二道 · CAS 条件更新", "UPDATE t_slot SET status=1, version=version+1\nWHERE id=? AND status=0 AND version=?", "数据库在行锁内完成「判断+修改」，两条线程只有一条拿到影响行数 1", PRIMARY),
         ("第三道 · 唯一索引", "uk_appt_slot(slot_id)", "任何漏网的重复插入被数据库拒绝，事务回滚", TEAL)]
y = 1.75
for name, code, why, color in gates:
    rect(s, 0.75, y, 7.4, 1.45, fill=WHITE, line=BORDER)
    rect(s, 0.75, y, 0.07, 1.45, fill=color, shape=MSO_SHAPE.RECTANGLE)
    text(s, 1.0, y + 0.1, 6.9, 0.3, name, size=14, bold=True, color=DARK)
    text(s, 1.0, y + 0.45, 6.9, 0.55, code, size=10, color=PRIMARY_D)
    text(s, 1.0, y + 1.0, 6.9, 0.38, why, size=10.5, color=GRAY)
    y += 1.6

rect(s, 8.55, 1.75, 4.15, 2.5, fill=RGBColor(0xE8, 0xF1, 0xFF))
text(s, 8.75, 1.88, 3.8, 0.3, "为什么不用 SELECT … FOR UPDATE", size=13, bold=True, color=PRIMARY_D)
text(s, 8.75, 2.25, 3.8, 1.9,
     "挂号是短事务、高冲突场景。悲观锁把行锁持有到事务结束，并发一高就排队；"
     "CAS 只在写的瞬间加锁，失败方立刻拿到反馈，代价仅一次重试。", size=11.5,
     color=RGBColor(0x0E, 0x4A, 0xA6), line_spacing=1.4)
rect(s, 8.55, 4.45, 4.15, 1.5, fill=RGBColor(0xFF, 0xFB, 0xF5), line=RGBColor(0xFD, 0xE6, 0x8A))
text(s, 8.75, 4.55, 3.8, 1.3,
     "现场演示：两个浏览器登录不同患者，同时点同一个号序提交 —— 只有一个成功，另一个提示「手慢了」。",
     size=11, color=RGBColor(0x78, 0x35, 0x0F), line_spacing=1.4)
footer(s, 7)

# ======================= 8 难点二：状态机与事务 =======================
s = slide(); header(s, "难点二：状态机与事务边界", "CORE · 2")
rows = [["当前状态", "操作", "目标状态", "实现要点"],
        ["BOOKED 已预约", "医生接诊", "VISITED 已就诊", "WHERE id=? AND status='BOOKED'，号源同时置 2"],
        ["BOOKED 已预约", "患者取消", "CANCELLED 已取消", "就诊日须在今天之后；退号 + 账单置退"],
        ["BOOKED 已预约", "过期未到", "NO_SHOW 爽约", "守护线程每日执行：work_date < 今天"],
        ["VISITED 已就诊", "完成就诊", "FINISHED 已完成", "WHERE id=? AND status='VISITED'"]]
table(s, 0.75, 1.72, 11.85, rows, col_w=[2.4, 1.6, 2.2, 5.2], size=11.5, row_h=0.48)

text(s, 0.78, 4.3, 5.6, 0.35, "四个必须事务的方法", size=15, bold=True, color=DARK)
tx = ["RegisterService.book　占号 + 写单 + 写账单",
      "RegisterService.cancel　改单 + 退号 + 退款",
      "ClinicService.visit　改单 + 改号 + 建病历",
      "ClinicService.saveRecord　病历 + 处方主从表 + 账单"]
text(s, 0.78, 4.72, 6.0, 1.8, ["· " + t for t in tx], size=12, color=TEXT, line_spacing=1.7)

rect(s, 7.05, 4.3, 5.55, 2.05, fill=RGBColor(0xE8, 0xF7, 0xEE), line=RGBColor(0xBB, 0xF7, 0xD0))
text(s, 7.25, 4.42, 5.2, 0.32, "状态迁移为什么要带旧状态条件", size=13, bold=True, color=RGBColor(0x15, 0x80, 0x3D))
text(s, 7.25, 4.78, 5.15, 1.45,
     "患者取消与医生接诊可能同时发生。带条件更新时，后到的那条影响行数为 0，"
     "直接被拒绝并提示刷新，不会出现「已取消又被接诊」的脏数据。", size=11,
     color=RGBColor(0x16, 0x65, 0x34), line_spacing=1.4)
footer(s, 8)

# ======================= 9 主链路演示 =======================
s = slide(); header(s, "主链路：一次挂号要穿过哪些表", "DEMO")
steps = [("① 选号挂号", "t_slot.status 0→1\nt_appointment +1\nt_bill(REG) +1", PRIMARY),
         ("② 医生接诊", "t_appointment → VISITED\nt_slot.status 1→2\nt_medical_record +1", TEAL),
         ("③ 开处方", "t_prescription +1\n明细 +N 条\nt_bill(PRESCRIPTION) 生成", ORANGE),
         ("④ 窗口收费", "t_bill.pay_status 0→1\n发票号写入\nt_prescription.status → 1", GREEN)]
for i, (title, body, color) in enumerate(steps):
    x = 0.72 + i * 3.12
    rect(s, x, 1.9, 2.75, 2.15, fill=WHITE, line=BORDER)
    rect(s, x, 1.9, 2.75, 0.62, fill=color)
    text(s, x + 0.15, 1.99, 2.5, 0.4, title, size=14, bold=True, color=WHITE)
    text(s, x + 0.18, 2.65, 2.45, 1.3, body, size=11, color=TEXT, line_spacing=1.5)
    if i < 3:
        text(s, x + 2.78, 2.75, 0.35, 0.4, "→", size=18, bold=True, color=GRAY)

text(s, 0.78, 4.35, 7.9, 0.4, "这条链路的共同点：每一步都同时改多张表，所以都必须在事务里", size=14, bold=True, color=DARK)
text(s, 0.78, 4.85, 8.0, 1.7,
     ["· 挂号：t_slot + t_appointment + t_bill（三张）",
      "· 接诊：t_appointment + t_slot + t_medical_record（三张）",
      "· 开方：t_medical_record + t_prescription + 明细 + t_bill（四张）",
      "· 收费：t_bill + t_prescription（两张）"],
     size=12, color=TEXT, line_spacing=1.6)
rect(s, 9.0, 4.4, 3.6, 1.95, fill=LIGHT)
text(s, 9.18, 4.52, 3.3, 0.3, "数一数：一次完整就诊", size=11.5, bold=True, color=DARK)
text(s, 9.18, 4.88, 3.3, 1.35,
     "从挂号到收费，一条预约单最多牵动 6 张表共 12 次写操作，全部由状态条件与事务保护。",
     size=10.5, color=GRAY, line_spacing=1.4)
footer(s, 9)

# ======================= 10 时序图（大图） =======================
s = slide(); header(s, "挂号时序：占号与写单必须同一事务", "SEQUENCE")
pic(s, "figs/fig3-4_seq_book.png", 0.5, 1.5, 8.7)
rect(s, 9.45, 1.65, 3.3, 2.7, fill=RGBColor(0xE8, 0xF1, 0xFF))
text(s, 9.62, 1.78, 3.0, 0.3, "为什么必须同一事务", size=12.5, bold=True, color=PRIMARY_D)
text(s, 9.62, 2.12, 3.0, 2.1,
     ["先写单后占号：占号失败会留下指向被占号的脏单。",
      "先占号后写单：写单失败（唯一索引冲突）必须回滚占号，否则号被锁死却无人使用。"],
     size=10.5, color=RGBColor(0x0E, 0x4A, 0xA6), line_spacing=1.45)
rect(s, 9.45, 4.55, 3.3, 1.8, fill=RGBColor(0xFF, 0xFB, 0xF5), line=RGBColor(0xFD, 0xE6, 0x8A))
text(s, 9.62, 4.65, 3.0, 1.6,
     "答辩常问：事务回滚点在哪？→ 在 Service 的 catch 里 rollback；DAO 从不自己 commit。",
     size=10.5, color=RGBColor(0x78, 0x35, 0x0F), line_spacing=1.45)
footer(s, 10)

# ======================= 10 八项基础能力 =======================
s = slide(); header(s, "八项基础能力对照（答辩自查）", "CHECKLIST")
rows = [["#", "能力项", "落点", "现场怎么验"],
        ["1", "用户与权限", "三角色 + AuthFilter + changeSessionId", "未登录直访内页被拦；患者访 /admin 得 403"],
        ["2", "查询与分页", "科室+关键字；日期区间+状态+单号", "改每页条数、组合条件查询"],
        ["3", "增删改查与校验", "科室/医生/排班/就诊人/处方全 CRUD", "提交空值、超长、非法格式"],
        ["4", "文件上传", "医生头像 Part API + 2MB/格式校验", "上传后列表立即显示"],
        ["5", "状态流转与事务", "预约单状态链 + 四个事务方法", "挂号/取消后核对三张表"],
        ["6", "统计与导出", "ECharts 三图 + CSV（UTF-8 BOM）", "打开看板；Excel 打开导出的 CSV"],
        ["7", "会话与监听器", "session-timeout 30；在线人数；定时爽约", "右上角在线人数随登录退出变化"],
        ["8", "测试与部署", "JUnit 5 共 30 条用例；README 部署说明", "跑测试；按文档从零部署"]]
table(s, 0.75, 1.68, 11.85, rows, col_w=[0.5, 2.1, 4.6, 4.4], size=10.5, row_h=0.53)
footer(s, 11)

# ======================= 11 统计看板 =======================
s = slide(); header(s, "统计看板：用原生 SQL 聚合，不在 Java 里循环", "STAT")
pic(s, "figs/fig3-9_proto_stat.png", 0.8, 1.8, 6.9)
bullets(s, 8.0, 1.85, 4.7, [
    ("趋势", "近 7 天挂号量：缺失日期补 0，折线不断"),
    ("分布", "科室挂号分布：GROUP BY 一次查完"),
    ("工作量", "医生接诊量 Top6：LIMIT 排序"),
    ("卡片", "爽约率、号源使用率由聚合 SQL 直接算"),
    ("导出", "挂号明细 CSV，带 UTF-8 BOM，Excel 不乱码"),
], size=13)
rect(s, 8.0, 5.6, 4.7, 0.85, fill=RGBColor(0xFF, 0xFB, 0xF5), line=RGBColor(0xFD, 0xE6, 0x8A))
text(s, 8.15, 5.68, 4.4, 0.7, "避坑：最初在循环里逐条查号源数量（N+1），列表页 3s；改子查询+聚合后 <200ms。",
     size=10.5, color=RGBColor(0x78, 0x35, 0x0F), line_spacing=1.3)
footer(s, 12)

# ======================= 12 测试 =======================
s = slide(); header(s, "测试：30 条用例，5 个缺陷全部修复", "TEST")
rows = [["类型", "数量", "覆盖重点", "结果"],
        ["单元测试", "17", "加盐 MD5、CSV 转义、JSON 转义、分页边界、注册校验", "全部通过"],
        ["集成测试", "10", "越权拦截、验证码、挂号主链路、并发抢号、退号、接诊开方、收费导出", "全部通过"]]
table(s, 0.75, 1.7, 11.85, rows, col_w=[1.4, 0.9, 7.6, 1.6], size=11.5, row_h=0.55)

text(s, 0.78, 3.15, 5.5, 0.35, "缺陷记录（节选）", size=15, bold=True, color=DARK)
bugs = [("B-01", "并发点两次出现两张单", "只做先查后改 → 改 CAS + 唯一索引"),
        ("B-02", "取消后号源仍显示已预约", "退号在事务外 → 三步并入同一事务"),
        ("B-03", "排班列表 3s", "N+1 查询 → 相关子查询聚合"),
        ("B-04", "CSV 中文乱码", "未写 UTF-8 BOM"),
        ("B-05", "头像上传后列表仍旧图", "保存后未回填并重查")]
text(s, 0.78, 3.6, 6.2, 2.6, ["· %s　%s　→　%s" % b for b in bugs], size=11.5, color=TEXT, line_spacing=1.65)

rect(s, 7.2, 3.15, 5.4, 2.9, fill=RGBColor(0xE8, 0xF1, 0xFF))
text(s, 7.4, 3.28, 5.0, 0.32, "遗留问题（写进「后续工作」，不虚增）", size=13, bold=True, color=PRIMARY_D)
text(s, 7.4, 3.68, 5.0, 2.25,
     ["① 并发仅验证到两人级，未做压力测试",
      "② 爽约标记为单机守护线程，多实例会重复执行",
      "③ 权限到 URL 前缀级，数据级权限靠 Service 比对，较脆弱",
      "④ ECharts 依赖 CDN，离线机房需替换本地文件"],
     size=11, color=RGBColor(0x0E, 0x4A, 0xA6), line_spacing=1.6)
footer(s, 13)

# ======================= 13 分工与收获 =======================
s = slide(); header(s, "分工、收获与后续", "SUMMARY")
cols = [("章钧 · 后端/数据库", ["数据库 12 张表与索引设计", "号源 CAS 扣号与四个事务方法", "AuthFilter / 监听器 / 统计聚合"], PRIMARY),
        ("李昌奕 · 前端 JSP", ["双端页面框架与 app.css", "EL/JSTL 渲染与表单校验", "ECharts 三图与上传交互"], TEAL),
        ("杨旺 · 测试/文档", ["30 条用例设计与执行", "缺陷登记与回归", "设计文档与操作手册"], ORANGE)]
for i, (name, items, color) in enumerate(cols):
    x = 0.75 + i * 4.05
    rect(s, x, 1.72, 3.8, 2.6, fill=WHITE, line=BORDER)
    rect(s, x, 1.72, 3.8, 0.06, fill=color, shape=MSO_SHAPE.RECTANGLE)
    text(s, x + 0.2, 1.88, 3.4, 0.32, name, size=13.5, bold=True, color=DARK)
    text(s, x + 0.2, 2.28, 3.45, 1.9, ["· " + it for it in items], size=11, color=GRAY, line_spacing=1.55)

text(s, 0.78, 4.5, 11.8, 0.35, "三点收获", size=15, bold=True, color=DARK)
text(s, 0.78, 4.92, 11.8, 1.6,
     ["① 数据库不只是存数据的地方，它是正确性的最后一道防线——唯一索引与应用层校验缺一不可。",
      "② 分层不是为了好看，是为了改得动：事务收在 Service、SQL 收在 DAO、页面只留展示。",
      "③ 文档里写的功能必须点得开；没做完的写进「后续工作」，而不是假装做完了。"],
     size=12.5, color=TEXT, line_spacing=1.6)
rect(s, 0.75, 6.35, 11.85, 0.6, fill=RGBColor(0xE8, 0xF1, 0xFF))
text(s, 0.95, 6.44, 11.5, 0.4, "谢谢老师，欢迎提问。", size=13, bold=True, color=PRIMARY_D)
footer(s, 14, 14)

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
