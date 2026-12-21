# -*- coding: utf-8 -*-
"""生成第 1 周交付物「界面原型」的 7 幅低保真线框图（带编号标注）。
输出到 docs/proto/ 目录，供 build_prototype_doc.py 组装 docx。"""
import os
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "proto")
os.makedirs(OUT, exist_ok=True)

BLUE = (22, 119, 255)
BLUE_D = (21, 94, 200)
BLUE_L = (232, 241, 255)
DARK = (31, 41, 55)
GRAY = (107, 114, 128)
GRAY_L = (148, 163, 184)
LINE = (203, 213, 225)
BG = (245, 247, 250)
WHITE = (255, 255, 255)
GREEN = (22, 163, 74)
GREEN_L = (220, 252, 231)
ORANGE = (234, 88, 12)
ORANGE_L = (255, 237, 213)
RED = (220, 38, 38)
RED_L = (254, 226, 226)
SLATE = (30, 41, 59)
NOTIMPL = (229, 231, 235)
NOTIMPL_T = (71, 85, 105)

W, H = 1160, 700


def f(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def new_canvas():
    img = Image.new("RGB", (W, H), WHITE)
    return img, ImageDraw.Draw(img)


def rrect(d, x, y, w, h, r=10, fill=None, outline=None, width=2):
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=fill, outline=outline, width=width)


def txt(d, x, y, s, size=16, bold=False, color=DARK, anchor="lt"):
    d.text((x, y), s, font=f(size, bold), fill=color, anchor=anchor)


def ctext(d, cx, cy, s, size=16, bold=False, color=DARK):
    d.text((cx, cy), s, font=f(size, bold), fill=color, anchor="mm")


def topbar(d, right=""):
    d.rectangle([0, 0, W, 56], fill=BLUE)
    txt(d, 28, 14, "仁和医院 · 门诊预约挂号系统", 21, True, WHITE)
    if right:
        txt(d, W - 28, 29, right, 15, False, WHITE, anchor="rm")


def callout(d, x, y, n):
    r = 15
    d.ellipse([x - r, y - r, x + r, y + r], fill=ORANGE, outline=WHITE, width=2)
    ctext(d, x, y - 1, str(n), 16, True, WHITE)


def badge(d, x, y, w, h, s, fg, bg, size=14, bold=True):
    rrect(d, x, y, w, h, r=h // 2, fill=bg, outline=None)
    ctext(d, x + w / 2, y + h / 2, s, size, bold, fg)


def button(d, x, y, w, h, s, primary=True, size=16, disabled=False):
    if disabled:
        rrect(d, x, y, w, h, r=8, fill=(241, 245, 249), outline=LINE)
        ctext(d, x + w / 2, y + h / 2, s, size, False, GRAY)
    elif primary:
        rrect(d, x, y, w, h, r=8, fill=BLUE, outline=BLUE)
        ctext(d, x + w / 2, y + h / 2, s, size, True, WHITE)
    else:
        rrect(d, x, y, w, h, r=8, fill=WHITE, outline=LINE)
        ctext(d, x + w / 2, y + h / 2, s, size, False, DARK)


def input_box(d, x, y, w, h, placeholder="", size=15):
    rrect(d, x, y, w, h, r=8, fill=WHITE, outline=LINE)
    if placeholder:
        txt(d, x + 14, y + h / 2, placeholder, size, False, GRAY, anchor="lm")


def notimpl(d, x, y, w, h, text, n=None):
    """灰色块 = 未实现 / 后续迭代"""
    rrect(d, x, y, w, h, r=8, fill=NOTIMPL, outline=GRAY_L)
    ctext(d, x + w / 2, y + h / 2 - 1, text, 15, True, NOTIMPL_T)
    if n is not None:
        callout(d, x + 18, y + h / 2, n)


# ============================================================ P-01 登录页
def p01():
    img = Image.new("RGB", (W, 720), BG)
    d = ImageDraw.Draw(img)
    topbar(d)
    # 中央卡片
    rrect(d, 360, 74, 440, 560, r=14, fill=WHITE, outline=LINE)
    ctext(d, 580, 104, "门诊预约挂号系统", 26, True)
    ctext(d, 580, 136, "仁和医院 · 患者 / 医生 / 挂号员统一入口", 14, False, GRAY)

    txt(d, 400, 166, "账号", 15, True)
    input_box(d, 400, 190, 360, 40, "请输入账号（最多 20 位）")
    callout(d, 782, 210, 1)

    txt(d, 400, 244, "密码", 15, True)
    input_box(d, 400, 268, 360, 40, "请输入密码")
    callout(d, 782, 288, 2)

    txt(d, 400, 322, "验证码", 15, True)
    input_box(d, 400, 346, 190, 40, "4 位字符")
    rrect(d, 602, 346, 158, 40, r=8, fill=(241, 245, 249), outline=LINE)
    ctext(d, 681, 364, "7 K 3 M", 22, True, (37, 99, 235))
    ctext(d, 681, 396, "点击图片刷新", 9, False, GRAY)
    callout(d, 488, 402, 3)
    callout(d, 782, 366, 4)

    button(d, 400, 424, 360, 44, "登  录", True, 17)
    callout(d, 782, 446, 5)

    rrect(d, 400, 482, 360, 34, r=6, fill=RED_L, outline=None)
    ctext(d, 580, 499, "提示：账号或密码错误，请重新输入", 14, True, RED)
    callout(d, 368, 499, 6)

    txt(d, 400, 530, "还没有账号？", 14, False, GRAY)
    d.text((496, 530), "立即注册", font=f(14, True), fill=BLUE)
    d.line([496, 548, 552, 548], fill=BLUE, width=1)
    callout(d, 572, 539, 7)
    d.text((400, 560), "← 不登录，先看看科室", font=f(14), fill=BLUE)
    callout(d, 566, 569, 8)

    txt(d, 400, 594, "演示账号：patient1 / zhaoyi / admin　密码 123456", 11, False, GRAY)

    # 未实现块（卡片下方）
    notimpl(d, 300, 656, 560, 42, "微信一键登录 / 短信验证码登录（未实现，后续迭代）", 9)
    img.save(os.path.join(OUT, "P01_login.png"))
    print("P01 ok")


# ============================================================ P-03 科室选择页
def p03():
    img, d = new_canvas()
    d.rectangle([0, 0, W, H], fill=BG)
    topbar(d)
    # 顶部导航条
    d.rectangle([0, 56, W, 104], fill=WHITE)
    d.line([0, 104, W, 104], fill=LINE, width=1)
    navs = ["首页", "我的预约", "我的缴费", "就诊人管理"]
    x = 40
    for i, s in enumerate(navs):
        d.text((x, 69), s, font=f(16, True if i == 0 else False), fill=BLUE if i == 0 else DARK)
        x += 112
    if True:
        d.line([40, 98, 72, 98], fill=BLUE, width=3)
    # 右侧未登录状态
    txt(d, 940, 70, "未登录", 15, True, ORANGE)
    txt(d, 1000, 70, "登录", 15, True, BLUE)
    txt(d, 1045, 70, "注册", 15, True, BLUE)
    txt(d, 1092, 70, "｜", 14, False, LINE)
    callout(d, 1120, 80, 1)

    # 面包屑
    txt(d, 40, 118, "首页  /  选择科室", 14, False, GRAY)
    callout(d, 170, 128, 2)

    # 未登录提示条
    rrect(d, 40, 148, 1080, 46, r=8, fill=BLUE_L, outline=(191, 219, 254))
    txt(d, 60, 171, "提示：您当前未登录，可浏览科室、医生与排班余号；点击「去预约」时再登录或注册（注册成功自动回到预约页）。",
        14, False, BLUE_D, anchor="lm")
    callout(d, 1104, 171, 3)

    # 标题
    txt(d, 40, 214, "选择科室", 23, True)
    txt(d, 156, 222, "共 8 个一级科室 · 点击科室查看出诊医生", 14, False, GRAY)
    callout(d, 420, 230, 4)

    # 8 个科室卡片 4x2
    depts = [
        ("内科", "含呼吸/消化/心血管/神经/内分泌 5 个二级科室"),
        ("外科", "含普外科、骨科、泌尿外科 3 个二级科室"),
        ("儿科", "小儿呼吸、发热、腹泻、湿疹等常见病"),
        ("皮肤科", "湿疹、痤疮、荨麻疹、脱发等"),
        ("五官科", "眼、耳鼻喉常见病与多发病"),
        ("口腔科", "牙体牙髓、牙周、拔牙与修复"),
        ("妇科", "妇科炎症、月经不调、孕期保健"),
        ("中医科", "中医调理、针灸推拿（暂无排班）"),
    ]
    cw, ch = 254, 152
    for i, (name, desc) in enumerate(depts):
        r, c = divmod(i, 4)
        x = 40 + c * (cw + 20)
        y = 258 + r * (ch + 18)
        rrect(d, x, y, cw, ch, r=10, fill=WHITE, outline=LINE)
        d.rectangle([x, y, x + cw, y + 6], fill=BLUE)
        txt(d, x + 18, y + 22, name, 19, True)
        txt(d, x + 18, y + 56, desc[:22], 12, False, GRAY)
        if len(desc) > 22:
            txt(d, x + 18, y + 74, desc[22:], 12, False, GRAY)
        button(d, x + 16, y + 104, 116, 32, "查看医生 →", False, 13)
        if i == 0:
            callout(d, x + 100, y + 32, 5)
            callout(d, x + 150, y + 120, 6)

    # 分页说明
    txt(d, 40, 604, "分页方式：科室共 8 个，一次全部展示、不分页（按科室编号升序；满 8 个后自动换行）。", 13, False, GRAY)
    callout(d, 620, 614, 7)

    # 未实现
    notimpl(d, 40, 636, 1080, 44, "科室搜索 / 按拼音首字母索引（未实现，后续迭代）", 8)
    img.save(os.path.join(OUT, "P03_depts.png"))
    print("P03 ok")


# ============================================================ P-05 排班与余号页
def p05():
    img, d = new_canvas()
    d.rectangle([0, 0, W, H], fill=BG)
    topbar(d)
    txt(d, 40, 72, "首页  /  内科  /  呼吸内科  /  赵一", 14, False, GRAY)

    # 医生信息卡
    rrect(d, 40, 98, 1080, 92, r=10, fill=WHITE, outline=LINE)
    d.ellipse([58, 112, 122, 176], fill=BLUE_L, outline=LINE)
    ctext(d, 90, 143, "赵", 26, True, BLUE)
    txt(d, 140, 116, "赵一  主任医师", 22, True)
    callout(d, 338, 130, 1)
    badge(d, 372, 118, 82, 28, "呼吸内科", BLUE_D, BLUE_L, 13)
    txt(d, 470, 122, "挂号费 ￥30.00", 16, True, ORANGE)
    callout(d, 632, 132, 2)
    txt(d, 140, 152, "擅长：慢性咳嗽、支气管哮喘、慢阻肺、肺部感染", 14, False, GRAY)
    txt(d, 910, 118, "出诊状态：正常出诊", 14, True, GREEN)
    callout(d, 1100, 128, 3)

    # 状态说明
    rrect(d, 40, 202, 1080, 38, r=6, fill=(241, 245, 249), outline=None)
    txt(d, 56, 221, "状态说明：", 13, True, DARK, anchor="lm")
    badge(d, 140, 210, 74, 22, "有号", GREEN, GREEN_L, 12)
    txt(d, 224, 221, "余号 > 0，可点击「去预约」", 13, False, GRAY, anchor="lm")
    badge(d, 470, 210, 74, 22, "约满", GRAY, (241, 245, 249), 12)
    txt(d, 556, 221, "余号 = 0，按钮置灰不可点", 13, False, GRAY, anchor="lm")
    txt(d, 880, 221, "已停诊班次不展示", 13, False, GRAY, anchor="lm")
    callout(d, 1104, 221, 4)

    # 排班行
    rows = [
        ("2026-12-19 周六", "上午", 12, "￥30.00"),
        ("2026-12-19 周六", "下午", 4, "￥30.00"),
        ("2026-12-20 周日", "上午", 15, "￥30.00"),
        ("2026-12-20 周日", "下午", 0, "￥30.00"),
    ]
    for i, (day, per, left, fee) in enumerate(rows):
        y = 254 + i * 82
        rrect(d, 40, y, 1080, 68, r=10, fill=WHITE, outline=LINE)
        txt(d, 62, y + 23, day, 17, True)
        if i == 0:
            callout(d, 240, y + 34, 5)
        badge(d, 268, y + 20, 62, 28, per, BLUE_D, BLUE_L, 13)
        if i == 0:
            callout(d, 344, y + 34, 6)
        if left > 0:
            txt(d, 360, y + 23, "余号 %d" % left, 16, True, GREEN)
            button(d, 950, y + 16, 140, 36, "去预约", True, 15)
        else:
            txt(d, 360, y + 23, "已约满", 16, True, GRAY)
            button(d, 950, y + 16, 140, 36, "已约满", disabled=True, size=15)
        if i == 0:
            callout(d, 450, y + 34, 7)
            callout(d, 1112, y + 34, 8)

    # 底部分页/操作说明
    txt(d, 40, 598, "分页方式：按就诊日期升序展示未来 7 天排班（最多 14 条），一次全部展示、不分页。", 13, False, GRAY)
    callout(d, 600, 608, 9)
    d.text((960, 598), "← 返回医生列表", font=f(14, True), fill=BLUE)
    callout(d, 1128, 608, 10)

    notimpl(d, 40, 634, 1080, 44, "按日期筛选 / 日历视图选号（未实现，后续迭代）", 11)
    img.save(os.path.join(OUT, "P05_schedule.png"))
    print("P05 ok")


# ============================================================ P-06 确认挂号页
def p06():
    img, d = new_canvas()
    d.rectangle([0, 0, W, H], fill=BG)
    topbar(d)
    txt(d, 40, 72, "首页  /  内科  /  呼吸内科  /  赵一  /  确认挂号", 14, False, GRAY)

    # 左：挂号信息详情卡
    rrect(d, 40, 100, 620, 478, r=10, fill=WHITE, outline=LINE)
    txt(d, 60, 118, "确认挂号信息", 20, True)
    callout(d, 250, 132, 1)
    rows = [
        ("医生", "赵一  主任医师"),
        ("科室", "呼吸内科"),
        ("就诊日期", "2026-12-19（周六） 上午"),
        ("号序", "第 5 号（09:00 - 09:30 就诊）"),
    ]
    for i, (k, v) in enumerate(rows):
        y = 166 + i * 50
        txt(d, 62, y, k, 15, False, GRAY)
        txt(d, 190, y, v, 16, True)
        if i == 0:
            callout(d, 396, y + 10, 2)
        if i == 2:
            callout(d, 476, y + 10, 3)
        d.line([62, y + 36, 638, y + 36], fill=(241, 245, 249))
    # 挂号费
    txt(d, 62, 372, "挂号费", 15, False, GRAY)
    txt(d, 190, 364, "￥30.00", 24, True, ORANGE)
    callout(d, 330, 376, 4)
    # 提示文案
    rrect(d, 62, 424, 576, 56, r=8, fill=ORANGE_L, outline=None)
    txt(d, 76, 440, "提示：请核对挂号信息；提交成功后进入「我的缴费」完成支付，", 13, False, (154, 52, 18))
    txt(d, 76, 460, "同一就诊人同一天同一时段只能预约 1 次，重复提交将被拒绝。", 13, False, (154, 52, 18))
    callout(d, 618, 452, 5)

    # 右：选择就诊人表单
    rrect(d, 680, 100, 440, 478, r=10, fill=WHITE, outline=LINE)
    txt(d, 700, 118, "选择就诊人", 20, True)
    callout(d, 824, 132, 6)
    patients = [
        ("张三（本人）", "男 · 430101********001", True),
        ("王秀兰（父母）", "女 · 430101********101", False),
        ("张小宝（子女）", "男 · 430101********303", False),
    ]
    for i, (nm, info, on) in enumerate(patients):
        y = 162 + i * 58
        rrect(d, 700, y, 400, 48, r=8, fill=(239, 246, 255) if on else WHITE,
              outline=BLUE if on else LINE)
        d.ellipse([714, y + 15, 732, y + 33], outline=BLUE if on else LINE, width=2)
        if on:
            d.ellipse([720, y + 21, 726, y + 27], fill=BLUE)
        txt(d, 744, y + 6, nm, 15, True)
        txt(d, 744, y + 26, info, 12, False, GRAY)
        if i == 0:
            callout(d, 1112, y + 24, 7)
    d.text((700, 344), "＋ 添加就诊人", font=f(14, True), fill=BLUE)
    callout(d, 812, 354, 8)

    # 错误提示条（状态）
    rrect(d, 700, 384, 400, 48, r=8, fill=RED_L, outline=None)
    txt(d, 716, 392, "提示：该号源刚被其他患者约走，请返回重新选择", 13, False, RED)
    txt(d, 716, 411, "（并发冲突时的失败提示，影响行数为 0）", 11, False, RED)
    callout(d, 1112, 408, 9)

    button(d, 700, 452, 400, 44, "确认挂号", True, 17)
    callout(d, 1112, 474, 10)
    button(d, 700, 506, 400, 38, "返回重选号源", False, 15)

    # 底部未实现
    notimpl(d, 40, 596, 1080, 44, "电子健康卡 / 医保直接结算、挂号费减免（未实现，后续迭代）", 11)

    # 底部说明
    txt(d, 40, 654, "字段说明：单选项默认选中「本人」；提交按钮在未选就诊人时禁用并提示「请先选择就诊人」。", 13, False, GRAY)
    callout(d, 630, 664, 12)
    img.save(os.path.join(OUT, "P06_confirm.png"))
    print("P06 ok")


# ============================================================ P-09 我的缴费页
def p09():
    img, d = new_canvas()
    d.rectangle([0, 0, W, H], fill=BG)
    topbar(d)
    # 顶部导航
    d.rectangle([0, 56, W, 104], fill=WHITE)
    d.line([0, 104, W, 104], fill=LINE)
    navs = ["首页", "我的预约", "我的缴费", "就诊人管理"]
    x = 40
    for i, s in enumerate(navs):
        d.text((x, 69), s, font=f(16, True if i == 2 else False), fill=BLUE if i == 2 else DARK)
        x += 112
    d.line([264, 98, 328, 98], fill=BLUE, width=3)
    txt(d, 900, 70, "张三（患者）", 15, True)
    txt(d, 1020, 70, "退出", 15, True, BLUE)

    # 待缴提醒
    rrect(d, 40, 122, 1080, 46, r=8, fill=ORANGE_L, outline=(253, 186, 116))
    txt(d, 58, 145, "提示：您有 2 笔费用待缴纳，请点击下方「去支付」完成缴费（支持支付宝 / 微信 / 现金）。",
        14, False, (154, 52, 18), anchor="lm")
    callout(d, 1104, 145, 1)

    # 卡片
    rrect(d, 40, 184, 1080, 412, r=10, fill=WHITE, outline=LINE)
    txt(d, 60, 200, "我的缴费", 20, True)
    callout(d, 158, 214, 2)

    # 表头
    hy = 246
    d.rectangle([52, hy, 1108, hy + 42], fill=(241, 245, 249))
    cols = [(70, "收费单号"), (260, "项目"), (500, "就诊人"), (620, "金额"), (740, "状态"), (920, "操作")]
    for cx, s in cols:
        txt(d, cx, hy + 21, s, 14, True, DARK, anchor="lm")
    if True:
        pass

    rows = [
        ("SF20261219001", "挂号费 · 呼吸内科 · 赵一", "张三", "￥30.00", "未缴", True),
        ("SF20261219002", "处方费 · 呼吸内科 · 赵一", "张三", "￥163.50", "未缴", True),
        ("SF20261218005", "挂号费 · 骨科 · 孙三", "李四", "￥20.00", "已缴", False),
        ("SF20261218004", "挂号费 · 儿科 · 李四", "张小宝", "￥15.00", "已缴", False),
    ]
    for i, (no, item, pat, amt, st, unpaid) in enumerate(rows):
        y = hy + 52 + i * 62
        txt(d, 70, y + 16, no, 13, False, DARK)
        txt(d, 260, y + 16, item, 14, False, DARK)
        txt(d, 500, y + 16, pat, 14, False, DARK)
        txt(d, 620, y + 16, amt, 14, True, DARK)
        if unpaid:
            badge(d, 740, y + 2, 64, 24, st, ORANGE, ORANGE_L, 12)
        else:
            badge(d, 740, y + 2, 64, 24, st, GREEN, GREEN_L, 12)
        if unpaid:
            button(d, 920, y + 1, 96, 28, "去支付", True, 13)
        else:
            txt(d, 920, y + 16, "—", 14, False, GRAY)
        d.line([60, y + 44, 1100, y + 44], fill=(241, 245, 249))
    callout(d, 160, hy + 21, 3)
    callout(d, 352, hy + 21, 4)
    callout(d, 696, hy + 21, 5)
    callout(d, 790, hy + 21, 6)
    callout(d, 1036, hy + 67, 7)

    # 分页条
    txt(d, 60, 556, "共 23 条 · 每页 10 条 · 第 1 / 3 页", 13, False, GRAY, anchor="lm")
    button(d, 420, 542, 76, 28, "上一页", False, 12)
    for k, lbl in enumerate(["1", "2", "3"]):
        xx = 506 + k * 38
        rrect(d, xx, 542, 30, 28, r=6, fill=BLUE if k == 0 else WHITE, outline=BLUE if k == 0 else LINE)
        ctext(d, xx + 15, 556, lbl, 13, True, WHITE if k == 0 else DARK)
    button(d, 640, 542, 76, 28, "下一页", False, 12)
    callout(d, 738, 556, 8)
    txt(d, 760, 556, "← 分页条（每页 10 条）", 12, False, GRAY, anchor="lm")

    # 空状态说明
    txt(d, 40, 612, "空状态：无账单时表格区显示「暂无账单记录」；「已缴」行无操作按钮（只读）。", 13, False, GRAY)
    callout(d, 620, 622, 9)

    notimpl(d, 40, 642, 1080, 42, "发票 PDF 下载 / 微信推送缴费提醒（未实现，后续迭代）", 10)
    img.save(os.path.join(OUT, "P09_bills.png"))
    print("P09 ok")


# ============================================================ P-10 支付确认页
def p10():
    img, d = new_canvas()
    d.rectangle([0, 0, W, H], fill=BG)
    topbar(d)
    txt(d, 40, 70, "我的缴费  /  支付确认", 14, False, GRAY)

    # 左：账单明细
    rrect(d, 40, 102, 520, 520, r=10, fill=WHITE, outline=LINE)
    txt(d, 62, 122, "支付确认", 20, True)
    callout(d, 164, 136, 1)
    rrect(d, 62, 162, 476, 212, r=8, fill=(248, 250, 252), outline=None)
    info = [("收费单号", "SF20261219001"), ("收费项目", "挂号费 · 呼吸内科 · 赵一"),
            ("就诊人", "张三（本人）"), ("缴费状态", "未缴")]
    for i, (k, v) in enumerate(info):
        y = 180 + i * 42
        txt(d, 80, y, k, 14, False, GRAY)
        txt(d, 180, y, v, 15, True if i != 3 else True,
            ORANGE if i == 3 else DARK)
    callout(d, 512, 214, 2)
    # 金额
    txt(d, 62, 400, "应付金额", 15, False, GRAY)
    txt(d, 62, 424, "￥30.00", 40, True, ORANGE)
    callout(d, 280, 446, 3)
    txt(d, 62, 492, "支付方式由患者自行选择，后台只读显示缴费结果。", 13, False, GRAY)

    # 右：支付方式
    rrect(d, 580, 102, 540, 520, r=10, fill=WHITE, outline=LINE)
    txt(d, 602, 122, "选择支付方式（必选）", 20, True)
    callout(d, 810, 136, 4)
    ways = [("支付宝", "手机扫码支付", "支", BLUE, True),
            ("微信支付", "手机扫码支付", "微", GREEN, False),
            ("现金（到院窗口）", "到院收费窗口缴纳", "现", ORANGE, False)]
    for i, (nm, sub, ic, col, on) in enumerate(ways):
        y = 168 + i * 96
        rrect(d, 602, y, 496, 78, r=10, fill=(239, 246, 255) if on else WHITE,
              outline=BLUE if on else LINE, width=3 if on else 2)
        rrect(d, 618, y + 17, 44, 44, r=8, fill=col)
        ctext(d, 640, y + 39, ic, 18, True, WHITE)
        txt(d, 678, y + 14, nm, 17, True)
        txt(d, 678, y + 42, sub, 12, False, GRAY)
        if on:
            d.ellipse([1062, y + 28, 1088, y + 54], fill=BLUE)
            txt(d, 1075, y + 40, "√", 18, True, WHITE, anchor="mm")
        else:
            d.ellipse([1062, y + 28, 1088, y + 54], outline=LINE, width=2)
        if i == 0:
            callout(d, 1136, y + 39, 5)
        if i == 1:
            callout(d, 1136, y + 39, 6)
        if i == 2:
            callout(d, 1136, y + 39, 7)

    # 提示文案
    rrect(d, 602, 460, 496, 48, r=8, fill=BLUE_L, outline=None)
    txt(d, 618, 468, "提示：支付成功后立即生成发票号并记为已缴；", 13, False, BLUE_D)
    txt(d, 618, 487, "未缴费不影响当天就诊，但请在就诊前完成缴纳。", 13, False, BLUE_D)
    callout(d, 1112, 484, 8)

    button(d, 602, 524, 496, 46, "确认支付 ￥30.00", True, 17)
    callout(d, 1112, 547, 9)
    button(d, 602, 582, 496, 34, "返回我的缴费", False, 14)
    callout(d, 1112, 599, 10)

    notimpl(d, 40, 636, 1080, 42, "支付宝 / 微信真实扫码支付网关（当前为模拟支付，未接入 SDK）", 11)
    img.save(os.path.join(OUT, "P10_pay.png"))
    print("P10 ok")


# ============================================================ P-17 后台统计看板
def p17():
    img, d = new_canvas()
    d.rectangle([0, 0, W, H], fill=BG)
    # 侧边栏
    d.rectangle([0, 0, 216, H], fill=SLATE)
    d.rectangle([0, 0, 216, 72], fill=(15, 23, 42))
    rrect(d, 20, 20, 34, 34, r=8, fill=BLUE)
    ctext(d, 37, 37, "＋", 22, True, WHITE)
    txt(d, 64, 18, "仁和医院", 17, True, WHITE)
    txt(d, 64, 42, "门诊挂号后台", 11, False, (148, 163, 184))
    # 菜单
    def menu(y, title, items, active=None):
        d.polygon([(22, y + 4), (34, y + 4), (28, y + 13)], fill=(148, 163, 184))
        txt(d, 40, y, title, 12, True, (148, 163, 184))
        yy = y + 24
        for it in items:
            if it == active:
                d.rectangle([0, yy - 4, 216, yy + 28], fill=BLUE)
                txt(d, 36, yy, it, 15, True, WHITE)
            else:
                txt(d, 36, yy, it, 15, False, (203, 213, 225))
            yy += 38
        return yy
    y = 92
    y = menu(y, "业务管理", ["排班与号源", "收费管理"])
    callout(d, 196, 106, 1)
    y = menu(y + 8, "基础资料", ["科室管理", "医生管理"])
    y = menu(y + 8, "统计分析", ["统计看板"], active="统计看板")
    txt(d, 22, 660, "在线 3 人", 12, False, (148, 163, 184))

    # 顶栏
    d.rectangle([216, 0, W, 60], fill=WHITE)
    d.line([216, 60, W, 60], fill=LINE)
    txt(d, 240, 18, "统计看板", 20, True)
    callout(d, 338, 30, 2)
    txt(d, 830, 30, "在线 3 人  ｜  王挂号（管理员）  ｜  退出", 14, False, GRAY, anchor="lm")
    callout(d, 1136, 30, 3)

    # KPI
    kpis = [("今日挂号", "38", "较昨日 +6", BLUE), ("待就诊", "21", "当日预约未到", ORANGE),
            ("累计接诊", "156", "本月累计", GREEN), ("爽约率", "3.2%", "近 7 天", GRAY)]
    for i, (k, v, sub, col) in enumerate(kpis):
        x = 236 + i * 224
        rrect(d, x, 78, 210, 78, r=10, fill=WHITE, outline=LINE)
        txt(d, x + 16, 90, k, 13, False, GRAY)
        txt(d, x + 16, 110, v, 26, True, DARK)
        txt(d, x + 110, 122, sub, 11, False, GRAY)
        if i == 0:
            callout(d, x + 196, 92, 4)

    # 图1 柱状图
    rrect(d, 236, 172, 456, 212, r=10, fill=WHITE, outline=LINE)
    txt(d, 254, 186, "近 7 天挂号量", 15, True)
    callout(d, 404, 196, 5)
    vals = [22, 26, 19, 31, 28, 35, 38]
    for i, v in enumerate(vals):
        h = v * 3.0
        x = 262 + i * 58
        d.rectangle([x, 348 - h, x + 34, 348], fill=BLUE)
        ctext(d, x + 17, 340 - h, str(v), 10, False, GRAY)
        ctext(d, x + 17, 362, "12-%d" % (11 + i), 10, False, GRAY)

    # 图2 环形图（近似画扇形）
    rrect(d, 712, 172, 424, 212, r=10, fill=WHITE, outline=LINE)
    txt(d, 730, 186, "科室分布（挂号占比）", 15, True)
    callout(d, 912, 196, 6)
    cx, cy, r = 830, 292, 58
    colors = [BLUE, ORANGE, GREEN, (139, 92, 246), (14, 165, 233), (236, 72, 153)]
    # 用 wedge
    d.pieslice([cx - r, cy - r, cx + r, cy + r], start=0, end=96, fill=BLUE)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], start=96, end=190, fill=ORANGE)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], start=190, end=268, fill=GREEN)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], start=268, end=360, fill=(139, 92, 246))
    d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=WHITE)
    ctext(d, cx, cy - 4, "797", 18, True)
    ctext(d, cx, cy + 16, "总挂号", 10, False, GRAY)
    labels = ["呼吸内科 18%", "消化内科 14%", "心血管内科 13%", "其他 55%"]
    for i, s in enumerate(labels):
        ly = 222 + i * 30
        d.rectangle([930, ly + 4, 944, ly + 18], fill=colors[i] if i < 3 else (139, 92, 246))
        txt(d, 952, ly, s, 12, False, DARK)

    # 图3 医生工作量排行
    rrect(d, 236, 398, 900, 160, r=10, fill=WHITE, outline=LINE)
    txt(d, 254, 410, "医生工作量 Top 6（近 7 天接诊量）", 15, True)
    callout(d, 530, 420, 7)
    tops = [("赵一 呼吸内科", 49), ("钱二 消化内科", 46), ("王强 心血管内科", 44),
            ("孙三 骨科", 41), ("李四 儿科", 39), ("冯涛 神经内科", 36)]
    for i, (nm, v) in enumerate(tops):
        col = i % 3
        row = i // 3
        x = 254 + col * 294
        y = 442 + row * 52
        txt(d, x, y, nm, 12, False, DARK)
        d.rectangle([x, y + 20, x + 230, y + 34], fill=(241, 245, 249))
        d.rectangle([x, y + 20, x + int(230 * v / 52), y + 34], fill=BLUE)
        txt(d, x + 238, y + 19, str(v), 12, True, BLUE)

    # 底栏：筛选 + 导出
    rrect(d, 236, 572, 900, 44, r=8, fill=WHITE, outline=LINE)
    txt(d, 254, 594, "时间范围：", 13, False, GRAY, anchor="lm")
    badge(d, 336, 581, 70, 26, "近 7 天", BLUE_D, BLUE_L, 12)
    badge(d, 414, 581, 70, 26, "近 30 天", GRAY, (241, 245, 249), 12)
    callout(d, 510, 594, 8)
    button(d, 974, 580, 118, 28, "导出 CSV", True, 13)
    callout(d, 1128, 594, 9)
    txt(d, 600, 594, "分页：下方明细表每页 10 条，图表一次展示", 12, False, GRAY, anchor="lm")

    notimpl(d, 236, 628, 900, 42, "实时数据推送（WebSocket）/ 按月对比分析（未实现）", 10)
    img.save(os.path.join(OUT, "P17_stat.png"))
    print("P17 ok")


if __name__ == "__main__":
    p01(); p03(); p05(); p06(); p09(); p10(); p17()
    print("all prototype figures generated in", os.path.abspath(OUT))
