# -*- coding: utf-8 -*-
"""生成设计文档所需的示意图（架构图 / 用例图 / 类图 / 时序图 / 界面原型）。
输出 PNG 到 docs/figs/，供 HTML→DOCX 内嵌。"""
import os
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
os.makedirs(OUT, exist_ok=True)

BLUE = (22, 119, 255)
DARK = (31, 41, 55)
GRAY = (107, 114, 128)
LINE = (203, 213, 225)
LIGHT = (240, 245, 252)
TEAL = (19, 194, 194)
ORANGE = (217, 119, 6)


def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def canvas(w, h):
    img = Image.new("RGB", (w, h), "white")
    return img, ImageDraw.Draw(img)


def box(d, x, y, w, h, text, size=15, fill=None, outline=LINE, bold=False, radius=8, color=DARK, align="center"):
    d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline=outline, width=2)
    ft = f(size, bold)
    lines = text.split("\n")
    total = len(lines) * (size + 5)
    cy = y + (h - total) / 2
    for i, ln in enumerate(lines):
        if align == "center":
            tw = d.textlength(ln, font=ft)
            d.text((x + (w - tw) / 2, cy + i * (size + 5)), ln, font=ft, fill=color)
        else:
            d.text((x + 12, cy + i * (size + 5)), ln, font=ft, fill=color)


def ellipse(d, cx, cy, w, h, text, size=13, fill=(248, 251, 255), outline=BLUE):
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=fill, outline=outline, width=2)
    ft = f(size)
    tw = d.textlength(text, font=ft)
    d.text((cx - tw / 2, cy - size / 2 - 1), text, font=ft, fill=DARK)


def arrow(d, x1, y1, x2, y2, label="", size=12, color=GRAY, dash=False, arrow_head=True):
    if dash:
        # 手绘虚线
        n = max(2, int(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 / 9))
        for i in range(n):
            if i % 2 == 0:
                ax = x1 + (x2 - x1) * i / n
                ay = y1 + (y2 - y1) * i / n
                bx = x1 + (x2 - x1) * (i + 1) / n
                by = y1 + (y2 - y1) * (i + 1) / n
                d.line([ax, ay, bx, by], fill=color, width=2)
    else:
        d.line([x1, y1, x2, y2], fill=color, width=2)
    if arrow_head and not dash:
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        L = 9
        for s in (0.4, -0.4):
            d.line([x2, y2, x2 - L * math.cos(ang - s), y2 - L * math.sin(ang - s)], fill=color, width=2)
    if label:
        ft = f(size)
        lines = label.split("\n")
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        tw = max(d.textlength(ln, font=ft) for ln in lines)
        boxh = len(lines) * (size + 3)
        d.rectangle([mx - tw / 2 - 4, my - boxh + size - 2, mx + tw / 2 + 4, my + 6], fill="white")
        for i, ln in enumerate(lines):
            lw = d.textlength(ln, font=ft)
            d.text((mx - lw / 2, my - boxh + i * (size + 3) + 3), ln, font=ft, fill=color)


def title(d, text, w):
    ft = f(20, True)
    tw = d.textlength(text, font=ft)
    d.text(((w - tw) / 2, 18), text, font=ft, fill=DARK)


# ============================ 图 1 系统架构 ============================
def fig_arch():
    W, H = 1040, 660
    img, d = canvas(W, H)
    title(d, "医院门诊预约挂号系统 总体架构（MVC 三层 + 横切组件）", W)

    layers = [
        ("表现层  JSP + EL + JSTL 3.0（只负责展示，不写业务代码）",
         "patient/*.jsp    doctor/*.jsp    admin/*.jsp", LIGHT),
        ("控制层  Servlet 6.0（BaseServlet 按方法名分发）",
         "AuthServlet   PatientServlet   DoctorServlet   DeptServlet   DoctorAdminServlet\n"
         "ScheduleServlet   BillServlet   StatServlet", LIGHT),
        ("业务层  Service（事务边界、业务规则、校验）",
         "UserService  PatientService  BaseDataService  ScheduleService\n"
         "RegisterService（挂号主链路）  ClinicService（接诊处方）  BillService  StatService", LIGHT),
        ("数据访问层  DAO（PreparedStatement 预编译，无字符串拼接）",
         "BaseDao + UserDao / DepartmentDao / DoctorDao / ScheduleDao / SlotDao\n"
         "PatientDao / AppointmentDao / RecordDao / PrescriptionDao / BillDao / StatDao", LIGHT),
    ]
    y = 64
    for t1, t2, fill in layers:
        box(d, 40, y, 700, 96, "", fill=fill)
        ft1, ft2 = f(15, True), f(13)
        d.text((56, y + 12), t1, font=ft1, fill=BLUE)
        yy = y + 40
        for ln in t2.split("\n"):
            d.text((56, yy), ln, font=ft2, fill=DARK)
            yy += 22
        y += 112

    # 数据层
    box(d, 40, y, 700, 62, "MySQL 8.0 ｜ InnoDB ｜ utf8mb4 ｜ HikariCP 连接池（最大 10 连接）",
        size=15, fill=(232, 241, 255), bold=True)
    d.line([390, y, 390, y + 62], fill="white", width=2)

    # 横切
    box(d, 776, 64, 224, 148, "", fill=(246, 255, 255), outline=TEAL)
    d.text((792, 76), "横切组件", font=f(15, True), fill=TEAL)
    ft = f(13)
    for i, ln in enumerate(["EncodingFilter（UTF-8）", "AuthFilter（登录 + 角色）",
                            "AppContextListener（连接池）", "OnlineCountListener（在线数）",
                            "定时线程（爽约标记）"]):
        d.text((792, 106 + i * 21), "· " + ln, font=ft, fill=DARK)

    box(d, 776, 232, 224, 130, "", fill=(255, 251, 245), outline=ORANGE)
    d.text((792, 244), "工具与规范", font=f(15, True), fill=ORANGE)
    for i, ln in enumerate(["DBUtil（连接/释放）", "Page（分页）  JsonUtil", "MD5Util（加盐） CaptchaUtil",
                            "CsvUtil（导出 BOM）"]):
        d.text((792, 274 + i * 21), "· " + ln, font=ft, fill=DARK)

    box(d, 776, 382, 224, 118, "", fill=(250, 250, 250), outline=LINE)
    d.text((792, 394), "技术约束", font=f(15, True), fill=GRAY)
    for i, ln in enumerate(["JDK 17 / Tomcat 10.1", "jakarta.servlet.* 命名空间", "Maven 统一依赖",
                            "Git 每日提交"]):
        d.text((792, 424 + i * 21), "· " + ln, font=ft, fill=DARK)

    # 侧向箭头
    for yy in (112, 224, 336, 448):
        arrow(d, 742, yy, 772, yy, "", color=BLUE)
    arrow(d, 888, 212, 888, 228, "可调用", size=11, color=TEAL)

    img.save(os.path.join(OUT, "fig3-1_arch.png"))
    print("fig3-1 ok")


# ============================ 图 2 用例图 ============================
def fig_usecase():
    W, H = 1080, 780
    img, d = canvas(W, H)
    title(d, "系统用例图（图 2.1）", W)

    # 系统边界
    d.rounded_rectangle([250, 56, 800, 748], radius=10, outline=BLUE, width=3, fill=(252, 253, 255))
    ft = f(16, True)
    d.text((262, 64), "医院门诊预约挂号系统", font=ft, fill=BLUE)

    # 参与者（火柴人）
    def actor(x, y, name):
        d.ellipse([x - 11, y - 34, x + 11, y - 12], outline=DARK, width=2, fill="white")
        d.line([x, y - 12, x, y + 16], fill=DARK, width=2)
        d.line([x - 16, y - 2, x + 16, y - 2], fill=DARK, width=2)
        d.line([x, y + 16, x - 13, y + 40], fill=DARK, width=2)
        d.line([x, y + 16, x + 13, y + 40], fill=DARK, width=2)
        w = d.textlength(name, font=f(14, True))
        d.text((x - w / 2, y + 46), name, font=f(14, True), fill=DARK)

    actor(96, 150, "患者")
    actor(96, 420, "医生")
    actor(96, 660, "挂号员/管理员")

    # 用例
    uc = {
        "患者": [(400, 120, "注册 / 登录（含验证码）"), (650, 120, "浏览科室与医生"),
                 (400, 200, "查询排班与余号"), (650, 200, "预约挂号（选号+选就诊人）"),
                 (400, 280, "取消预约 / 查看我的预约"), (650, 280, "维护就诊人档案")],
        "医生": [(400, 400, "查看当日候诊列表"), (650, 400, "接诊（状态流转）"),
                 (400, 480, "书写病历"), (650, 480, "开处方（主从表）")],
        "管理员": [(400, 600, "科室与医生维护（含头像上传）"), (650, 600, "排班与号源生成/停诊"),
                   (400, 680, "收费与发票"), (650, 680, "统计看板与 CSV 导出")],
    }
    for k, items in uc.items():
        for cx, cy, name in items:
            ellipse(d, cx, cy, 190, 50, name)

    # 关联线用「总线」画法：一条竖线 + 若干水平支线，避免斜线穿过其他用例
    for actor_y, key in ((150, "患者"), (420, "医生"), (660, "管理员")):
        ys = [cy for _, cy, _ in uc[key]]
        x_bus = 158
        d.line([x_bus, min(ys), x_bus, max(ys)], fill=GRAY, width=2)
        d.line([116, actor_y, x_bus, min(ys) if abs(min(ys) - actor_y) < abs(max(ys) - actor_y) else max(ys)],
               fill=GRAY, width=2)
        for cx, cy, _ in uc[key]:
            start = x_bus if cx < 520 else 500
            d.line([start, cy, cx - 95, cy], fill=GRAY, width=2)

    # «include»：预约挂号必须完成选号
    arrow(d, 745, 226, 745, 254, "«include»", size=11, dash=True)

    d.text((30, 740), "说明：竖线为参与者与用例的关联总线（视觉简化，语义等同直连）；虚线为«include»——预约挂号必须先选号（扣减号源）才能生成预约单。",
           font=f(11.5), fill=GRAY)

    img.save(os.path.join(OUT, "fig2-1_usecase.png"))
    print("fig2-1 ok")


# ============================ 图 3 类图 ============================
def fig_class():
    W, H = 1120, 760
    img, d = canvas(W, H)
    title(d, "核心类图（图 3.3，省略 getter/setter）", W)

    def cls(x, y, name, fields, w=250):
        h = 30 + len(fields) * 19 + 12
        d.rounded_rectangle([x, y, x + w, y + h], radius=6, outline=BLUE, width=2, fill=(250, 252, 255))
        d.rectangle([x, y, x + w, y + 30], fill=(232, 241, 255), outline=BLUE, width=2)
        wt = d.textlength(name, font=f(14, True))
        d.text((x + (w - wt) / 2, y + 6), name, font=f(14, True), fill=BLUE)
        for i, fld in enumerate(fields):
            d.text((x + 10, y + 36 + i * 19), fld, font=f(11.5), fill=DARK)
        return (x, y, w, h)

    a = cls(30, 60, "User", ["- id : Integer", "- username : String", "- password : String(加盐MD5)",
                             "- role : String(PATIENT/DOCTOR/ADMIN)", "- status : Integer",
                             "+ isAdmin() : boolean"])
    b = cls(30, 240, "Patient（就诊人）", ["- id : Integer", "- userId : Integer", "- name : String",
                                        "- idCard : String", "- gender : Integer", "- relation : String",
                                        "+ getAge() : int"], w=250)
    c = cls(30, 430, "Department（科室）", ["- id : Integer", "- parentId : Integer", "- name : String",
                                          "- code : String", "- sortNo : Integer",
                                          "- children : List<Department>"])
    e = cls(330, 60, "Doctor", ["- id : Integer", "- userId : Integer", "- deptId : Integer",
                                "- name / title : String", "- specialty : String",
                                "- regFee : BigDecimal", "- status : Integer"])
    g = cls(330, 250, "Schedule（排班）", ["- id : Integer", "- doctorId : Integer", "- workDate : String",
                                         "- period : Integer(1上午/2下午)", "- maxNum : Integer",
                                         "- fee : BigDecimal", "+ getRemainCount() : int"])
    h = cls(330, 440, "Slot（号源）", ["- id : Integer", "- scheduleId : Integer", "- seqNo : Integer",
                                      "- fee : BigDecimal", "- status : Integer(0~3)",
                                      "- version : Integer(乐观锁)", "+ isAvailable() : boolean"])

    i = cls(630, 60, "Appointment（预约单）", ["- id / orderNo : String", "- userId / patientId : Integer",
                                             "- doctorId / deptId / slotId", "- workDate / period / seqNo",
                                             "- fee : BigDecimal", "- status : String", "- visitTime / cancelTime"], w=270)
    j = cls(630, 250, "MedicalRecord（病历）", ["- id : Integer", "- appointmentId : Integer",
                                              "- patientId / doctorId", "- chief(主诉)", "- diagnosis(诊断)",
                                              "- advice(医嘱)"], w=270)
    k = cls(630, 430, "Prescription（处方）", ["- id : Integer", "- recordId : Integer", "- appointmentId : Integer",
                                             "- totalAmount : BigDecimal", "- status : Integer",
                                             "- items : List<Item>"], w=270)
    m = cls(630, 600, "PrescriptionItem", ["- id : Integer", "- drugName / spec", "- quantity : Integer",
                                          "- unitPrice / amount", "- usageDesc : String"], w=270)

    n = cls(930, 250, "Bill（收费单）", ["- id / billNo", "- appointmentId", "- type : REG/PRESCRIPTION",
                                        "- amount : BigDecimal", "- payStatus : Integer",
                                        "- payWay / payTime / invoiceNo"], w=160)

    def rel(p1, p2, label, kind="1"):
        x1, y1 = p1[0] + p1[2], p1[1] + p1[3] / 2
        x2, y2 = p2[0], p2[1] + p2[3] / 2
        arrow(d, x1, y1, x2, y2, label, size=11, color=GRAY)

    rel(a, e, "1 — 0..1")
    rel(b, i, "1 — 0..n")
    rel(e, g, "1 — 0..n")
    rel(g, h, "1 — 1..n")
    rel(h, i, "1 — 0..1")
    rel(i, j, "1 — 0..1")
    rel(j, k, "1 — 0..1")
    rel(k, m, "1 — 1..n")
    rel(i, n, "1 — 0..2")

    img.save(os.path.join(OUT, "fig3-3_class.png"))
    print("fig3-3 ok")


# ============================ 图 4/5 时序图 ============================
def sequence(name, actors, msgs, note=None):
    n = len(actors)
    top = 78
    step = 46
    H = top + 60 + len(msgs) * step + (60 if note else 40)
    W = max(1040, n * 175)
    img, d = canvas(W, H)
    title(d, name, W)

    xs = []
    colw = (W - 80) / n
    for idx, a in enumerate(actors):
        cx = 40 + colw * idx + colw / 2
        xs.append(cx)
        box(d, cx - 74, top - 34, 148, 34, a, size=12.5, fill=(232, 241, 255), bold=True)
        arrow(d, cx, top, cx, H - 44, "", dash=True, color=LINE)

    y = top + 26
    for msg in msgs:
        frm, to, label = msg[0], msg[1], msg[2]
        dashed = len(msg) > 3 and msg[3] == "dash"
        arrow(d, xs[frm], y, xs[to], y, label, size=11.5,
              color=BLUE if not dashed else GRAY, dash=False)
        y += step

    if note:
        ft = f(11.5)
        d.rectangle([16, H - 40, W - 16, H - 10], fill=(255, 251, 235), outline=(253, 230, 138))
        d.text((26, H - 33), note, font=ft, fill=(120, 53, 15))

    img.save(os.path.join(OUT, name.split("（")[0].replace(" ", "_") + ".png"))
    print(name[:12], "ok")


def fig_seq_book():
    sequence(
        "图 3.4 预约挂号时序图（含乐观锁扣号）",
        ["患者浏览器", "PatientServlet", "RegisterService", "SlotDao", "AppointmentDao", "MySQL"],
        [
            (0, 1, "POST /patient/book  slotId, patientId"),
            (1, 2, "book(userId, patientId, slotId)"),
            (2, 5, "① 查就诊人归属 / 查号源状态（同一事务）"),
            (2, 3, "② takeSlot(slotId, version)"),
            (3, 5, "UPDATE t_slot SET status=1, version+1\nWHERE id=? AND status=0 AND version=?"),
            (3, 2, "返回影响行数（0=被抢，1=成功）"),
            (2, 4, "③ insert(appointment) 唯一索引 uk_appt_slot 兜底"),
            (2, 4, "④ insert(bill) 生成挂号费账单"),
            (2, 1, "commit()"),
            (1, 0, "redirect /patient/appointments（提示单号与号序）"),
        ],
        "关键：②③④ 在同一 Connection 内，任一失败 rollback；并发时只有一条线程拿到影响行数 1。")

    img_path = os.path.join(OUT, "图_3.4_预约挂号时序图.png")
    # 统一改名，避免中文文件名在 docx 里的路径问题
    if os.path.exists(img_path):
        os.replace(img_path, os.path.join(OUT, "fig3-4_seq_book.png"))
    print("fig3-4 renamed")


def fig_seq_visit():
    sequence(
        "图 3.5 接诊与开处方时序图",
        ["医生浏览器", "DoctorServlet", "ClinicService", "AppointmentDao", "RecordDao", "PrescriptionDao"],
        [
            (0, 1, "POST /doctor/visit appointmentId"),
            (1, 2, "visit(doctorId, appointmentId)"),
            (2, 3, "markVisited(id)  WHERE status='BOOKED'"),
            (3, 2, "影响行数 0 → 已被患者取消，抛出业务异常"),
            (2, 4, "insert(空病历) 若不存在"),
            (2, 1, "返回病历对象 → 转发 doctor/visit.jsp"),
            (0, 1, "POST /doctor/saveRecord 病历 + 处方明细"),
            (1, 2, "saveRecord(...) 金额=数量×单价（服务端算）"),
            (2, 4, "update 病历"),
            (2, 5, "insert/update 处方主表 + 明细（先删后插）"),
            (2, 3, "同步处方费账单金额"),
        ],
        "关键：接诊改「预约单 status + 号源 status」两张表，处方改「主表 + 明细 + 账单」三张表，均在同一事务内完成。")
    img_path = os.path.join(OUT, "图_3.5_接诊与开处方时序图.png")
    if os.path.exists(img_path):
        os.replace(img_path, os.path.join(OUT, "fig3-5_seq_visit.png"))
    print("fig3-5 renamed")


# ============================ 图 6-9 界面原型 ============================
def wireframe(name, draw_body, w=780, h=520):
    img, d = canvas(w, h)
    d.rounded_rectangle([10, 10, w - 10, h - 10], radius=10, outline=LINE, width=2, fill="white")
    d.rectangle([10, 10, w - 10, 52], fill=(22, 119, 255))
    d.text((28, 22), "仁和医院 · 门诊预约挂号", font=f(15, True), fill="white")
    draw_body(d, w, h)
    img.save(os.path.join(OUT, name))
    print(name, "ok")


def ph():
    def body(d, w, h):
        box(d, 250, 150, 300, 40, "账号 / 密码 / 验证码输入区", size=13, fill=(250, 250, 250))
        box(d, 250, 200, 300, 40, "验证码图片（点击刷新）", size=13, fill=(245, 247, 250))
        box(d, 250, 260, 300, 44, "登 录", size=14, fill=(22, 119, 255), outline=BLUE, bold=True, color="white")
        d.text((250, 320), "还没有账号？立即注册", font=f(12), fill=GRAY)
        d.text((250, 100), "医院门诊预约挂号系统", font=f(17, True), fill=DARK)
    wireframe("fig3-6_proto_login.png", body, 800, 400)


def ph_depts():
    def body(d, w, h):
        d.text((30, 66), "选择科室", font=f(15, True), fill=DARK)
        for i in range(3):
            for j in range(3):
                x, y = 30 + j * 250, 96 + i * 130
                box(d, x, y, 230, 110, "", fill=(250, 252, 255))
                d.text((x + 14, y + 12), ["内科", "外科", "儿科", "皮肤科", "五官科", "中医科"][(i * 3 + j) % 6],
                       font=f(14, True), fill=DARK)
                d.text((x + 14, y + 40), "科室简介占位文字…", font=f(11), fill=GRAY)
                box(d, x + 14, y + 68, 88, 26, "查看医生", size=11, fill=(232, 241, 255), outline=BLUE, color=BLUE)
    wireframe("fig3-7_proto_depts.png", body, 800, 520)


def ph_schedule():
    def body(d, w, h):
        d.text((30, 66), "赵一 主任医师 · 呼吸内科 · 挂号费 ￥30.00", font=f(14, True), fill=DARK)
        for i, (day, per, left) in enumerate([("2026-12-14", "上午", 12), ("2026-12-14", "下午", 4),
                                              ("2026-12-15", "上午", 15), ("2026-12-15", "下午", 0)]):
            y = 100 + i * 88
            box(d, 30, y, 730, 72, "", fill=(252, 253, 255))
            d.text((46, y + 12), day, font=f(13, True), fill=DARK)
            box(d, 150, y + 10, 62, 26, per, size=11, fill=(232, 241, 255), outline=BLUE, color=BLUE)
            if left > 0:
                d.text((240, y + 14), "余号 %d" % left, font=f(12), fill=(22, 163, 74))
                box(d, 640, y + 18, 96, 34, "去预约", size=12, fill=(22, 119, 255), outline=BLUE,
                    bold=True, color="white")
            else:
                d.text((240, y + 14), "已约满", font=f(12), fill=GRAY)
                box(d, 640, y + 18, 96, 34, "已约满", size=12, fill=(245, 245, 245), outline=LINE, color=GRAY)
    wireframe("fig3-8_proto_schedule.png", body, 800, 480)


def ph_stat():
    def body(d, w, h):
        for i, (label, val) in enumerate([("今日挂号", "38"), ("待就诊", "21"), ("累计接诊", "156"),
                                         ("爽约率", "3.2%")]):
            x = 26 + i * 186
            box(d, x, 70, 170, 66, "", fill=(252, 253, 255))
            d.text((x + 14, 80), label, font=f(11), fill=GRAY)
            d.text((x + 14, 100), val, font=f(20, True), fill=DARK)
        box(d, 26, 156, 360, 170, "近 7 天挂号量趋势（ECharts 折线）", size=12, fill=(246, 250, 255), outline=LINE)
        box(d, 400, 156, 360, 170, "科室分布（ECharts 饼图）", size=12, fill=(246, 250, 255), outline=LINE)
        box(d, 26, 340, 734, 130, "医生工作量 Top 6（ECharts 柱状图）", size=12, fill=(246, 250, 255), outline=LINE)
    wireframe("fig3-9_proto_stat.png", body, 800, 520)


# ============================ 图 3.2 数据库 E-R 图 ============================
def fig_er():
    import math
    W, H = 1000, 1395
    img, d = canvas(W, H)
    BW, BH = 270, 88
    A, B, C = 20, 365, 710
    R0, R1, R2, R3, R4, R5 = 50, 245, 440, 635, 830, 1025

    def fitted(text, maxw, size, bold):
        while size > 9:
            ft = f(size, bold)
            if d.textlength(text, font=ft) <= maxw:
                return ft, size
            size -= 0.5
        return f(9, bold), 9

    def ent(x, y, name, cn, key):
        d.rounded_rectangle([x, y, x + BW, y + BH], radius=8, fill=(250, 252, 255), outline=BLUE, width=2)
        d.rectangle([x, y, x + BW, y + 32], fill=(232, 241, 255), outline=BLUE, width=2)
        ft, sz = fitted(name, BW - 20, 20, True)
        tw = d.textlength(name, font=ft)
        d.text((x + (BW - tw) / 2, y + 4 + (20 - sz) * 0.3), name, font=ft, fill=BLUE)
        ft2, sz2 = fitted(cn, BW - 16, 15.5, False)
        tw2 = d.textlength(cn, font=ft2)
        d.text((x + (BW - tw2) / 2, y + 37), cn, font=ft2, fill=DARK)
        ft3, sz3 = fitted(key, BW - 12, 13.5, False)
        tw3 = d.textlength(key, font=ft3)
        d.text((x + (BW - tw3) / 2, y + 62), key, font=ft3, fill=(90, 98, 110))
        return (x, y, BW, BH)

    def tag(cx, cy, text, color=ORANGE, size=15):
        ft = f(size, True)
        wt = d.textlength(text, font=ft)
        d.rounded_rectangle([cx - wt / 2 - 6, cy - 13, cx + wt / 2 + 6, cy + 13],
                            radius=4, fill="white", outline=color, width=1)
        d.text((cx - wt / 2, cy - 10), text, font=ft, fill=color)

    def edge(p, q, label, many=True, one_ticks=1):
        x1, y1 = p
        x2, y2 = q
        d.line([x1, y1, x2, y2], fill=(80, 90, 105), width=2)
        ang = math.atan2(y2 - y1, x2 - x1)
        px, py = -math.sin(ang), math.cos(ang)
        if many:
            L = 16
            for da in (-0.45, 0, 0.45):
                d.line([x2, y2, x2 - L * math.cos(ang + da), y2 - L * math.sin(ang + da)], fill=(80, 90, 105), width=2)
        else:
            cx, cy = x2 - 10 * math.cos(ang), y2 - 10 * math.sin(ang)
            d.line([cx - 12 * px, cy - 12 * py, cx + 12 * px, cy + 12 * py], fill=(80, 90, 105), width=2)
        for k in range(one_ticks):
            cx = x1 + (10 + k * 8) * math.cos(ang)
            cy = y1 + (10 + k * 8) * math.sin(ang)
            d.line([cx - 11 * px, cy - 11 * py, cx + 11 * px, cy + 11 * py], fill=(80, 90, 105), width=2)
        tag((x1 + x2) / 2, (y1 + y2) / 2, label)

    # ---- 12 个实体（与 3.3.1 数据表清单逐一对应）----
    ent(A, R0, "t_user", "用户表", "PK id | UK username")
    ent(B, R0, "t_department", "科室表（树形自关联）", "PK id | UK code | parent_id 自关联")
    ent(C, R0, "t_login_log", "登录日志表", "PK id | FK user_id (SET NULL)")

    ent(A, R1, "t_patient", "就诊人表", "PK id | FK user_id")
    ent(B, R1, "t_doctor", "医生表", "PK id | UK user_id | FK dept_id")
    ent(C, R1, "t_schedule", "医生排班表", "PK id | UK(doctor_id,work_date,period)")

    ent(A, R2, "t_appointment", "预约挂号单表（业务主表）", "PK id | UK slot_id | 5 FK")
    ent(B, R2, "t_slot", "号源表（乐观锁 version）", "PK id | UK(schedule_id,seq_no) | 3 FK")

    ent(A, R3, "t_medical_record", "接诊记录表", "PK id | UK appointment_id | 3 FK")
    ent(B, R3, "t_bill", "收费单表", "PK id | UK bill_no | 2 FK")

    ent(A, R4, "t_prescription", "处方主表", "PK id | 4 FK")
    ent(A, R5, "t_prescription_item", "处方明细表", "PK id | FK prescription_id CASCADE")

    # ---- 关系连线（乌鸦脚=多端；单竖线=一端；标签写明基数）----
    # 用户 1 ── n 就诊人
    edge((155, R0 + BH), (155, R1), "1:n")
    # 用户 1 ── 1 医生账号（user_id 唯一）
    edge((A + BW, R0 + 25), (B, R1 + 40), "1:1", many=False)
    # 用户 1 ── n 登录日志（顶部绕行）
    d.line([155, R0, 155, 22, 845, 22, 845, R0], fill=(80, 90, 105), width=2)
    d.line([845, R0, 831, R0 - 14], fill=(80, 90, 105), width=2)
    d.line([845, R0, 845, R0 - 16], fill=(80, 90, 105), width=2)
    d.line([845, R0, 859, R0 - 14], fill=(80, 90, 105), width=2)
    d.line([143, 32, 167, 32], fill=(80, 90, 105), width=2)
    tag(610, 22, "1:n")
    # 科室 1 ── n 医生
    edge((500, R0 + BH), (500, R1), "1:n")
    # 科室 1 ── n 排班
    edge((B + BW, R0 + 55), (C, R1 + 40), "1:n")
    # 排班 1 ── n 号源
    edge((845, R1 + BH), (620, R2), "1:n")
    # 医生 1 ── n 预约单
    edge((B, R1 + 55), (250, R2), "1:n")
    # 就诊人 1 ── n 预约单
    edge((155, R1 + BH), (155, R2), "1:n")
    # 号源 1 ── 1 预约单（uk_appt_slot 唯一）
    edge((B, R2 + 40), (A + BW, R2 + 40), "1:1", many=False)
    # 预约单 1 ── 1 病历（uk_record_appt 唯一）
    edge((155, R2 + BH), (155, R3), "1:1", many=False)
    # 预约单 1 ── n 收费单（挂号费 + 处方费）
    edge((265, R2 + BH), (B, R3 + 35), "1:n")
    # 病历 1 ── n 处方
    edge((155, R3 + BH), (155, R4), "1:n")
    # 处方 1 ── n 处方明细
    edge((155, R4 + BH), (155, R5), "1:n")

    # ---- 图例与基数说明 ----
    LY = 1150
    d.rounded_rectangle([20, LY, 980, LY + 225], radius=10, fill=(248, 250, 252), outline=LINE, width=2)
    d.text((36, LY + 10), "关系基数说明（乌鸦脚=多端 n；单竖线=一端 1；两端均单线即 1:1）",
           font=f(17, True), fill=DARK)
    lines = [
        "1:1（唯一索引）：用户—医生账号 uk_doctor_user；预约单—号源 uk_appt_slot；预约单—病历 uk_record_appt",
        "1:n（一对多）：科室->医生/排班；医生->预约单；排班->号源；就诊人->预约单；预约单->收费单；病历->处方->明细",
        "m:n（多对多，拆成中间表）：就诊人—医生 经 t_appointment；处方—药品 经 t_prescription_item 明细表",
        "逻辑自关联（无外键）：t_department.parent_id -> t_department.id（1:n，根科室=0）；其余 24 个外键见 3.3.3",
        "实体名核对：排班表为 t_schedule（12 表与 3.3.1 清单一致，不存在 t_schedule_medical）",
    ]
    for i, ln in enumerate(lines):
        d.text((36, LY + 42 + i * 35), ln, font=f(14.6, i == 4), fill=(60, 68, 80) if i < 4 else DARK)

    img.save(os.path.join(OUT, "fig3-2_er.png"))
    print("fig3-2_er ok")


if __name__ == "__main__":
    fig_arch()
    fig_usecase()
    fig_er()
    fig_class()
    fig_seq_book()
    fig_seq_visit()
    ph()
    ph_depts()
    ph_schedule()
    ph_stat()
    print("ALL DONE ->", OUT)
