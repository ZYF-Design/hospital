# -*- coding: utf-8 -*-
"""为医院门诊预约挂号系统生成演示数据（可重复执行，已填充则跳过）。

用法：python tools/seed_demo.py [--force]
依赖：pymysql
"""
import hashlib
import os
import random
import re
import sys
from datetime import date, datetime, timedelta

import pymysql

# 连接参数优先取环境变量（DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME），
# 未设置时自动读取本地 src/main/resources/db.properties（该文件已被 .gitignore 排除，不随仓库分发）。
DB = dict(host=os.environ.get("DB_HOST", "127.0.0.1"),
          port=int(os.environ.get("DB_PORT", "3306")),
          user=os.environ.get("DB_USER", "root"),
          password=os.environ.get("DB_PASSWORD", ""),
          database=os.environ.get("DB_NAME", "hospital_registration"),
          charset="utf8mb4", autocommit=False)

_prop = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources", "db.properties")
if os.path.exists(_prop):
    _kv = {}
    for _line in open(_prop, encoding="utf-8"):
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            _kv[_k.strip()] = _v.strip()
    if "jdbc.url" in _kv:
        _m = re.search(r"//([^:/?]+)(?::(\d+))?/([^?]+)", _kv["jdbc.url"])
        if _m:
            DB["host"] = _m.group(1) or DB["host"]
            DB["port"] = int(_m.group(2) or 3306)
            DB["database"] = _m.group(3)
    if "DB_USER" not in os.environ and "jdbc.username" in _kv:
        DB["user"] = _kv["jdbc.username"]
    if "DB_PASSWORD" not in os.environ and "jdbc.password" in _kv:
        DB["password"] = _kv["jdbc.password"]

random.seed(20261214)

# ---------- 字典 ----------
NEW_DEPTS = [
    ("五官科", "WGK", "门诊楼 4 层 401-405", "眼科、耳鼻喉常见病诊治", 5, 0),
    ("口腔科", "KQK", "门诊楼 4 层 406-410", "龋齿、牙周炎、拔牙与修复", 6, 0),
    ("妇科", "FK", "门诊楼 3 层 311-315", "妇科常见病、孕期保健", 7, 0),
    ("心血管内科", "NK-XXG", "门诊楼 2 层 211-215", "高血压、冠心病、心律失常", 3, 1),
    ("神经内科", "NK-SJ", "门诊楼 2 层 216-220", "头痛、眩晕、脑血管疾病", 4, 1),
    ("泌尿外科", "WK-MN", "门诊楼 3 层 316-320", "泌尿系结石、前列腺疾病", 3, 4),
    ("内分泌科", "NK-NFM", "门诊楼 2 层 221-224", "糖尿病、甲状腺疾病", 5, 1),
]

NEW_DOCTORS = [
    ("doctor5", "周明", "五官科", "副主任医师", "白内障、青光眼、干眼症", 20),
    ("doctor6", "吴倩", "口腔科", "主治医师", "龋齿修复、牙周治疗", 15),
    ("doctor7", "郑丽", "妇科", "副主任医师", "妇科炎症、孕期保健", 20),
    ("doctor8", "王强", "心血管内科", "主任医师", "高血压、冠心病、心衰", 30),
    ("doctor9", "冯涛", "神经内科", "主治医师", "头痛、眩晕、失眠", 15),
    ("doctor10", "陈静", "泌尿外科", "主治医师", "泌尿系结石、前列腺炎", 15),
    ("doctor11", "褚敏", "内分泌科", "副主任医师", "糖尿病、甲亢、骨质疏松", 20),
    ("doctor12", "卫东", "呼吸内科", "住院医师", "慢性咳嗽、肺部感染", 10),
]


# 第二批医生：让每个二级科室至少 3 位医生（含普外科、皮肤科）
EXTRA_DOCTORS = [
    ("孔维", "呼吸内科", "主治医师", "慢阻肺、支气管哮喘", 15),
    ("吕静", "消化内科", "副主任医师", "胃食管反流、幽门螺杆菌根除", 20),
    ("施磊", "消化内科", "主治医师", "肠炎、便秘、消化不良", 15),
    ("张岚", "心血管内科", "副主任医师", "心律失常、高血压", 20),
    ("王敏", "心血管内科", "主治医师", "冠心病、高血脂", 15),
    ("李涛", "神经内科", "副主任医师", "脑血管病、头晕", 20),
    ("赵磊", "神经内科", "主治医师", "头痛、失眠", 15),
    ("陈芳", "内分泌科", "副主任医师", "甲亢、骨质疏松", 20),
    ("刘洋", "内分泌科", "主治医师", "糖尿病、肥胖症", 15),
    ("周强", "普外科", "主任医师", "胆囊结石、疝气", 30),
    ("吴刚", "普外科", "副主任医师", "甲状腺、乳腺疾病", 20),
    ("郑凯", "普外科", "主治医师", "阑尾炎、静脉曲张", 15),
    ("冯刚", "骨科", "主任医师", "脊柱退变、腰椎间盘突出", 30),
    ("陈林", "骨科", "主治医师", "骨折、肩周炎", 15),
    ("褚涛", "泌尿外科", "副主任医师", "肾结石、膀胱炎", 20),
    ("卫斌", "泌尿外科", "主治医师", "前列腺增生、尿路感染", 15),
    ("蒋雯", "儿科", "副主任医师", "小儿呼吸道感染、腹泻", 20),
    ("沈露", "儿科", "主治医师", "小儿湿疹、发热", 15),
    ("韩明", "皮肤科", "主任医师", "银屑病、白癜风", 30),
    ("杨婷", "皮肤科", "副主任医师", "湿疹、痤疮", 20),
    ("朱琳", "皮肤科", "主治医师", "荨麻疹、脱发", 15),
    ("秦声", "五官科", "主任医师", "中耳炎、鼻窦炎", 30),
    ("许宁", "五官科", "主治医师", "咽喉炎、扁桃体炎", 15),
    ("何洁", "口腔科", "副主任医师", "牙周炎、牙髓炎", 20),
    ("吕冰", "口腔科", "主治医师", "智齿拔除、根管治疗", 15),
    ("施雅", "妇科", "主任医师", "子宫肌瘤、月经不调", 30),
    ("张丽", "妇科", "主治医师", "妇科炎症、备孕指导", 15),
]

NEW_PATIENTS = [
    ("patient4", "刘洋", "430101199803030101", 1, "1998-03-03", "13900000021"),
    ("patient5", "陈晨", "430101200105050202", 2, "2001-05-05", "13900000022"),
    ("patient6", "杨帆", "430101199707070303", 1, "1997-07-07", "13900000023"),
    ("patient7", "赵敏", "430101200209090404", 2, "2002-09-09", "13900000024"),
    ("patient8", "黄磊", "430101199511110505", 1, "1995-11-11", "13900000025"),
    ("patient9", "周婷", "430101200312120606", 2, "2003-12-12", "13900000026"),
    ("patient10", "吴昊", "430101199001010707", 1, "1990-01-01", "13900000027"),
    ("patient11", "徐蕾", "430101200404040808", 2, "2004-04-04", "13900000028"),
    ("patient12", "孙浩", "430101198808080909", 1, "1988-08-08", "13900000029"),
]

# 家属就诊人（挂在已有账号下）
FAMILY = [
    ("王秀兰", "430101196005050101", 2, "1960-05-05", "家属"),
    ("李国强", "430101196207070202", 1, "1962-07-07", "父母"),
    ("张小宝", "430101201903030303", 1, "2019-03-03", "子女"),
    ("刘思远", "430101201606060404", 1, "2016-06-06", "子女"),
    ("陈美玲", "430101197004040505", 2, "1970-04-04", "父母"),
    ("马文博", "430101201202020606", 1, "2012-02-02", "子女"),
    ("何丽娟", "430101196808080707", 2, "1968-08-08", "父母"),
    ("罗建国", "430101195909090808", 1, "1959-09-09", "父母"),
    ("谢雨欣", "430101200508080909", 2, "2005-08-08", "家属"),
    ("唐志强", "430101198606060101", 1, "1986-06-06", "家属"),
    ("曹雪", "430101199404040202", 2, "1994-04-04", "家属"),
    ("邓伟", "430101199202020303", 1, "1992-02-02", "家属"),
    ("范晓燕", "430101198808080404", 2, "1988-08-08", "家属"),
    ("彭勇", "430101198101010505", 1, "1981-01-01", "家属"),
    ("蒋丽", "430101199707070606", 2, "1997-07-07", "家属"),
    ("韩磊", "430101200010100707", 1, "2000-10-10", "家属"),
    ("沈佳", "430101200303030808", 2, "2003-03-03", "家属"),
]

CHIEFS = ["咳嗽 3 天，伴咽痛", "上腹隐痛 1 周，饭后加重", "发热 2 天，最高 38.6℃",
          "头晕伴乏力 3 天", "右膝关节疼痛 1 月余", "反复鼻塞流涕 2 周",
          "牙龈肿痛 5 天", "腰部酸痛伴尿频 3 天", "血糖控制不佳，复查",
          "皮肤瘙痒起红疹 1 周", "视力模糊 1 月", "心悸胸闷 2 天"]
DIAGNOSES = ["急性上呼吸道感染", "慢性胃炎", "高血压 2 级", "2 型糖尿病",
             "膝关节骨性关节炎", "过敏性鼻炎", "牙周炎", "泌尿系感染",
             "支气管炎", "湿疹", "结膜炎", "心律失常 房早"]
ADVICES = ["多饮水，注意休息，3 天后复诊", "清淡饮食，忌辛辣，2 周后复查",
           "按时服药，监测血压，1 月后随访", "避免受凉，症状加重及时就诊",
           "控制饮食，适量运动，定期复查"]
DRUGS = [("阿莫西林胶囊", "0.25g*24 粒", 18.50), ("布洛芬缓释胶囊", "0.3g*20 粒", 22.00),
         ("奥美拉唑肠溶胶囊", "20mg*14 粒", 26.80), ("氨氯地平片", "5mg*28 片", 32.00),
         ("二甲双胍片", "0.5g*48 片", 19.60), ("氯雷他定片", "10mg*12 片", 15.80),
         ("头孢克肟分散片", "0.1g*12 片", 28.50), ("蒙脱石散", "3g*10 袋", 12.40)]
USAGES = ["口服 一次 1 粒 一日 3 次", "口服 一次 1 片 一日 1 次", "口服 一次 2 片 一日 2 次",
          "温水冲服 一次 1 袋 一日 3 次", "外用 适量 一日 2 次"]


def md5_salt(pwd, username):
    return hashlib.md5(("%s:%s" % (pwd, username)).encode("utf-8")).hexdigest()


def counts(cur):
    out = {}
    for t in ("t_user", "t_department", "t_doctor", "t_schedule", "t_slot",
              "t_patient", "t_appointment", "t_medical_record", "t_prescription", "t_bill"):
        cur.execute("SELECT COUNT(*) FROM " + t)
        out[t] = cur.fetchone()[0]
    return out


def main():
    force = "--force" in sys.argv
    conn = pymysql.connect(**DB)
    cur = conn.cursor()
    before = counts(cur)
    print("当前数据：", {k.replace("t_", ""): v for k, v in before.items()})
    if before["t_appointment"] > 60 and not force:
        print("\n预约单已超过 60 条，视为已填充。要重新生成请加 --force（会先清理演示数据）")
        return

    if force:
        print("清理旧演示数据 ...")
        cur.execute("DELETE FROM t_prescription_item")
        cur.execute("DELETE FROM t_prescription")
        cur.execute("DELETE FROM t_medical_record")
        cur.execute("DELETE FROM t_bill")
        cur.execute("DELETE FROM t_appointment")
        cur.execute("UPDATE t_slot SET status = 0, version = version + 1 WHERE status IN (1, 2)")
        cur.execute("DELETE FROM t_login_log")

    # ---------- 1. 科室 ----------
    cur.execute("SELECT id, name FROM t_department")
    dept = {name: i for i, name in cur.fetchall()}
    for name, code, loc, intro, sort_no, parent in NEW_DEPTS:
        if name in dept:
            continue
        pid = 0
        if parent == 1:
            pid = dept.get("内科", 0)
        elif parent == 4:
            pid = dept.get("外科", 0)
        cur.execute("INSERT INTO t_department (parent_id, name, code, location, intro, sort_no, status) "
                    "VALUES (%s,%s,%s,%s,%s,%s,1)", (pid, name, code, loc, intro, sort_no))
        dept[name] = cur.lastrowid
    print("科室补充完成，共", len(dept), "个")

    # ---------- 2. 医生 ----------
    cur.execute("SELECT id, name FROM t_doctor")
    exist_doc = {n for _, n in cur.fetchall()}
    for username, name, dept_name, title, spec, fee in NEW_DOCTORS:
        dept_id = dept.get(dept_name)
        if dept_id is None:
            print("跳过（科室不存在）：", name, dept_name)
            continue
        if name in exist_doc:
            cur.execute("UPDATE t_doctor SET dept_id=%s WHERE name=%s", (dept_id, name))
            continue
        cur.execute("SELECT id FROM t_user WHERE username=%s", (username,))
        row = cur.fetchone()
        if row:
            uid = row[0]
        else:
            cur.execute("INSERT INTO t_user (username, password, real_name, phone, gender, role, status) "
                        "VALUES (%s,%s,%s,%s,%s,'DOCTOR',1)",
                        (username, md5_salt("123456", username), name,
                         "1390000%04d" % random.randint(1000, 9999), random.choice([1, 2])))
            uid = cur.lastrowid
        cur.execute("INSERT INTO t_doctor (user_id, dept_id, name, title, specialty, intro, reg_fee, status) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,1)",
                    (uid, dept_id, name, title, spec, "%s，%s，门诊经验丰富。" % (title, spec), fee))
    # 第二批医生：给每个二级科室补到 3 位
    cur.execute("SELECT name FROM t_doctor")
    exist_names = {n for (n,) in cur.fetchall()}
    seq = 13
    for name, dept_name, title, spec, fee in EXTRA_DOCTORS:
        dept_id = dept.get(dept_name)
        username = "doctor%d" % seq
        seq += 1
        if dept_id is None or name in exist_names:
            continue
        cur.execute("SELECT id FROM t_user WHERE username=%s", (username,))
        row = cur.fetchone()
        if row:
            uid = row[0]
        else:
            cur.execute("INSERT INTO t_user (username, password, real_name, phone, gender, role, status) "
                        "VALUES (%s,%s,%s,%s,%s,'DOCTOR',1)",
                        (username, md5_salt("123456", username), name,
                         "139%08d" % random.randint(0, 99999999), random.choice([1, 2])))
            uid = cur.lastrowid
        cur.execute("INSERT INTO t_doctor (user_id, dept_id, name, title, specialty, intro, reg_fee, status) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,1)",
                    (uid, dept_id, name, title, spec, "%s，擅长%s。" % (title, spec), fee))

    cur.execute("SELECT id, dept_id, reg_fee FROM t_doctor")
    doctors = cur.fetchall()
    print("医生补充完成，共", len(doctors), "位")

    # ---------- 3. 患者与就诊人 ----------
    for username, name, idcard, gender, birth, phone in NEW_PATIENTS:
        cur.execute("SELECT id FROM t_user WHERE username=%s", (username,))
        row = cur.fetchone()
        if row:
            uid = row[0]
        else:
            cur.execute("INSERT INTO t_user (username, password, real_name, phone, id_card, gender, role, status) "
                        "VALUES (%s,%s,%s,%s,%s,%s,'PATIENT',1)",
                        (username, md5_salt("123456", username), name, phone, idcard, gender))
            uid = cur.lastrowid
        cur.execute("SELECT COUNT(*) FROM t_patient WHERE id_card=%s", (idcard,))
        if cur.fetchone()[0] == 0:
            cur.execute("INSERT INTO t_patient (user_id, name, id_card, gender, birth, phone, relation) "
                        "VALUES (%s,%s,%s,%s,%s,%s,'本人')", (uid, name, idcard, gender, birth, phone))

    cur.execute("SELECT id FROM t_user WHERE role='PATIENT' ORDER BY id")
    patient_users = [r[0] for r in cur.fetchall()]
    for name, idcard, gender, birth, relation in FAMILY:
        cur.execute("SELECT COUNT(*) FROM t_patient WHERE id_card=%s", (idcard,))
        if cur.fetchone()[0] == 0:
            uid = random.choice(patient_users)
            cur.execute("INSERT INTO t_patient (user_id, name, id_card, gender, birth, phone, relation) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (uid, name, idcard, gender, birth, "1390000%04d" % random.randint(1000, 9999), relation))

    cur.execute("SELECT id, user_id FROM t_patient")
    patients = cur.fetchall()
    print("就诊人补充完成，共", len(patients), "人")

    # ---------- 4. 排班与号源（过去 6 天 + 今天 + 未来 6 天，趋势图才有历史数据） ----------
    today = date.today()
    created_sched = 0
    for d in range(-6, 7):
        work_date = today + timedelta(days=d)
        for doc_id, dept_id, fee in doctors:
            for period in (1, 2):
                cur.execute("SELECT id FROM t_schedule WHERE doctor_id=%s AND work_date=%s AND period=%s",
                            (doc_id, work_date, period))
                row = cur.fetchone()
                if row:
                    sched_id = row[0]
                    cur.execute("SELECT COUNT(*) FROM t_slot WHERE schedule_id=%s", (sched_id,))
                    if cur.fetchone()[0] > 0:
                        continue
                else:
                    cur.execute("INSERT INTO t_schedule (doctor_id, dept_id, work_date, period, max_num, fee, status) "
                                "VALUES (%s,%s,%s,%s,15,%s,1)", (doc_id, dept_id, work_date, period, fee))
                    sched_id = cur.lastrowid
                    created_sched += 1
                for seq in range(1, 16):
                    cur.execute("INSERT INTO t_slot (schedule_id, doctor_id, dept_id, work_date, period, "
                                "seq_no, fee, status, version) VALUES (%s,%s,%s,%s,%s,%s,%s,0,0)",
                                (sched_id, doc_id, dept_id, work_date, period, seq, fee))
    print("新增排班", created_sched, "个")

    # ---------- 5. 预约单 ----------
    cur.execute("SELECT id, doctor_id, dept_id, work_date, period, seq_no, fee FROM t_slot WHERE status=0")
    slots = list(cur.fetchall())
    random.shuffle(slots)

    used = set()          # (patient_id, work_date, period) 去重
    n = 0
    for slot in slots:
        slot_id, doc_id, dept_id, work_date, period, seq_no, fee = slot
        days = (work_date - today).days
        # 按日期远近决定占用率与状态分布：历史多、未来少，符合真实门诊
        if days < 0:
            ratio, weights, statuses = 0.90, [5, 4, 1], ["VISITED", "FINISHED", "NO_SHOW"]
        elif days == 0:
            ratio, weights, statuses = 0.55, [5, 4, 1], ["BOOKED", "VISITED", "FINISHED"]
        else:
            ratio, weights, statuses = 0.30, [19, 1], ["BOOKED", "CANCELLED"]
        if random.random() > ratio * random.uniform(0.72, 1.0):
            continue
        pid, uid = random.choice(patients)
        key = (pid, work_date, period)
        if key in used:
            continue
        status = random.choices(statuses, weights)[0]

        used.add(key)
        order_no = "GH%s%04d" % (work_date.strftime("%Y%m%d"), n + 1)
        visit_time = None
        if status in ("VISITED", "FINISHED"):
            visit_time = datetime.combine(work_date, datetime.min.time()) + timedelta(
                hours=9 if period == 1 else 14, minutes=random.randint(0, 50))
        cur.execute("INSERT INTO t_appointment (order_no, user_id, patient_id, doctor_id, dept_id, slot_id, "
                    "work_date, period, seq_no, fee, status, visit_time) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (order_no, uid, pid, doc_id, dept_id, slot_id, work_date, period, seq_no, fee,
                     status, visit_time))
        appt_id = cur.lastrowid
        n += 1

        # 号源状态同步
        if status in ("VISITED", "FINISHED"):
            cur.execute("UPDATE t_slot SET status=2, version=version+1 WHERE id=%s", (slot_id,))
        elif status == "CANCELLED":
            pass  # 号源保持可用
        else:
            cur.execute("UPDATE t_slot SET status=1, version=version+1 WHERE id=%s", (slot_id,))

        # 挂号费账单
        pay_status = 1 if random.random() < 0.75 and status != "CANCELLED" else (2 if status == "CANCELLED" else 0)
        pay_time = datetime.combine(work_date, datetime.min.time()) + timedelta(hours=8, minutes=random.randint(0, 59)) \
            if pay_status == 1 else None
        cur.execute("INSERT INTO t_bill (bill_no, appointment_id, patient_id, type, amount, pay_status, pay_way, "
                    "pay_time, invoice_no) VALUES (%s,%s,%s,'REG',%s,%s,%s,%s,%s)",
                    ("SF%s%04d" % (work_date.strftime("%Y%m%d"), n), appt_id, pid, fee, pay_status,
                     random.choice(["CASH", "ALIPAY", "WECHAT"]) if pay_status == 1 else None,
                     pay_time, ("FP%08d" % random.randint(10000000, 99999999)) if pay_status == 1 else None))

        # 已就诊 / 完成 → 病历 + 处方
        if status in ("VISITED", "FINISHED"):
            cur.execute("INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice) "
                        "VALUES (%s,%s,%s,%s,%s,%s)",
                        (appt_id, pid, doc_id, random.choice(CHIEFS),
                         random.choice(DIAGNOSES), random.choice(ADVICES)))
            rec_id = cur.lastrowid
            items = random.sample(DRUGS, random.randint(1, 3))
            total = 0
            item_rows = []
            for drug, spec, price in items:
                qty = random.randint(1, 3)
                amount = round(price * qty, 2)
                total += amount
                item_rows.append((drug, spec, qty, price, amount, random.choice(USAGES)))
            presc_status = 1 if random.random() < 0.7 else 0
            cur.execute("INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, "
                        "total_amount, status) VALUES (%s,%s,%s,%s,%s,%s)",
                        (rec_id, appt_id, pid, doc_id, round(total, 2), presc_status))
            presc_id = cur.lastrowid
            for drug, spec, qty, price, amount, usage in item_rows:
                cur.execute("INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, "
                            "unit_price, amount, usage_desc) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (presc_id, drug, spec, qty, price, amount, usage))
            if total > 0:
                p_pay = 1 if presc_status == 1 else 0
                p_time = datetime.combine(work_date, datetime.min.time()) + timedelta(hours=15) if p_pay else None
                cur.execute("INSERT INTO t_bill (bill_no, appointment_id, patient_id, type, amount, pay_status, "
                            "pay_way, pay_time, invoice_no) VALUES (%s,%s,%s,'PRESCRIPTION',%s,%s,%s,%s,%s)",
                            ("SF%sP%04d" % (work_date.strftime("%Y%m%d"), n), appt_id, pid, round(total, 2),
                             p_pay, "WECHAT" if p_pay else None, p_time,
                             ("FP%08d" % random.randint(10000000, 99999999)) if p_pay else None))
    print("生成预约单", n, "条")

    # 过去日期没被约走的号源标记为过期停诊，避免后台出现「昨天的号还能约」
    cur.execute("UPDATE t_slot SET status=3 WHERE work_date < %s AND status=0", (today,))

    # 统一按医生所在科室回填 dept_id，防止历史数据挂在不存在的科室上
    cur.execute("UPDATE t_schedule s JOIN t_doctor d ON d.id = s.doctor_id SET s.dept_id = d.dept_id")
    cur.execute("UPDATE t_slot s JOIN t_doctor d ON d.id = s.doctor_id SET s.dept_id = d.dept_id")
    cur.execute("UPDATE t_appointment a JOIN t_doctor d ON d.id = a.doctor_id SET a.dept_id = d.dept_id")

    # ---------- 6. 登录日志 ----------
    cur.execute("SELECT id, username FROM t_user")
    users = cur.fetchall()
    for _ in range(60):
        uid, uname = random.choice(users)
        t = datetime.now() - timedelta(days=random.randint(0, 6), hours=random.randint(0, 12),
                                       minutes=random.randint(0, 59))
        cur.execute("INSERT INTO t_login_log (user_id, username, ip, result, login_time) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (uid, uname, "127.0.0.1", "SUCCESS" if random.random() < 0.85 else "FAIL", t))

    conn.commit()
    after = counts(cur)
    print("\n生成后数据：", {k.replace("t_", ""): v for k, v in after.items()})
    cur.close()
    conn.close()
    print("\n完成。演示账号：patient1~patient12 / doctor 各账号，密码均为 123456")


if __name__ == "__main__":
    main()
