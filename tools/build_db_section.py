# -*- coding: utf-8 -*-
"""生成设计文档 3.3 数据库设计 章节（数据表清单 + E-R 图 + 12 张字段设计表 + 索引/外键说明），
替换 docs/设计文档.html 中 3.3 节到 3.4 节之间的内容。"""
import os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(BASE, "docs", "设计文档.html")

# 字段行：(字段名, 类型, 长度, 允许空, 默认值, 主/外键, 索引, 说明)
TABLES = [
    dict(name="t_user", cn="用户表", rows_init=10,
         cons="主键：id（自增）｜ 唯一索引：uk_user_username(username) ｜ 普通索引：idx_user_role(role) ｜ 外键：无",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "用户主键"),
             ("username", "VARCHAR", "32", "否", "—", "—", "唯一 uk_user_username", "登录账号（唯一，防并发重复注册）"),
             ("password", "CHAR", "32", "否", "—", "—", "—", "密码（加盐 MD5，32 位）"),
             ("real_name", "VARCHAR", "32", "否", "—", "—", "—", "真实姓名"),
             ("phone", "VARCHAR", "11", "是", "NULL", "—", "—", "手机号"),
             ("id_card", "VARCHAR", "18", "是", "NULL", "—", "—", "身份证号"),
             ("gender", "TINYINT", "—", "是", "0", "—", "—", "性别：0 未知 1 男 2 女"),
             ("role", "VARCHAR", "16", "否", "—", "—", "普通 idx_user_role", "角色：PATIENT / DOCTOR / ADMIN"),
             ("status", "TINYINT", "—", "否", "1", "—", "—", "状态：1 正常 0 禁用"),
             ("avatar", "VARCHAR", "200", "是", "NULL", "—", "—", "头像相对路径"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_department", cn="科室表", rows_init=8,
         cons="主键：id（自增）｜ 唯一索引：uk_dept_code(code) ｜ 普通索引：idx_dept_parent(parent_id) ｜ 外键：无（parent_id 为逻辑自关联，根科室=0）",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "科室主键"),
             ("parent_id", "INT", "—", "否", "0", "—（逻辑自关联）", "普通 idx_dept_parent", "父科室 id；0 表示一级科室"),
             ("name", "VARCHAR", "50", "否", "—", "—", "—", "科室名称"),
             ("code", "VARCHAR", "20", "是", "NULL", "—", "唯一 uk_dept_code", "科室编码"),
             ("location", "VARCHAR", "100", "是", "NULL", "—", "—", "位置（楼层诊区）"),
             ("intro", "VARCHAR", "500", "是", "NULL", "—", "—", "科室简介"),
             ("sort_no", "INT", "—", "否", "0", "—", "—", "排序号"),
             ("status", "TINYINT", "—", "否", "1", "—", "—", "1 启用 0 停用"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_doctor", cn="医生表", rows_init=6,
         cons="主键：id（自增）｜ 唯一索引：uk_doctor_user(user_id) ｜ 普通索引：idx_doctor_dept(dept_id) ｜ 外键：fk_doctor_user(user_id)→t_user(id)、fk_doctor_dept(dept_id)→t_department(id)，均 RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "医生主键"),
             ("user_id", "INT", "—", "否", "—", "外键→t_user(id) RESTRICT", "唯一 uk_doctor_user（外键索引）", "对应登录账号（1:1）"),
             ("dept_id", "INT", "—", "否", "—", "外键→t_department(id) RESTRICT", "普通 idx_doctor_dept（外键索引）", "所属科室"),
             ("name", "VARCHAR", "32", "否", "—", "—", "—", "医生姓名"),
             ("title", "VARCHAR", "20", "是", "NULL", "—", "—", "职称：主任／副主任／主治／住院医师"),
             ("specialty", "VARCHAR", "200", "是", "NULL", "—", "—", "擅长方向"),
             ("intro", "VARCHAR", "500", "是", "NULL", "—", "—", "医生简介"),
             ("avatar", "VARCHAR", "200", "是", "NULL", "—", "—", "照片相对路径"),
             ("reg_fee", "DECIMAL", "8,2", "否", "10.00", "—", "—", "挂号费（默认号源价格）"),
             ("status", "TINYINT", "—", "否", "1", "—", "—", "1 出诊中 0 停诊"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_schedule", cn="医生排班表", rows_init=84,
         cons="主键：id（自增）｜ 唯一索引：uk_sched(doctor_id, work_date, period) ｜ 普通索引：idx_sched_date(work_date) ｜ 外键：fk_sched_doctor(doctor_id)→t_doctor(id)、fk_sched_dept(dept_id)→t_department(id)，均 RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "排班主键"),
             ("doctor_id", "INT", "—", "否", "—", "外键→t_doctor(id) RESTRICT", "唯一 uk_sched 第 1 列（外键索引）", "出诊医生"),
             ("dept_id", "INT", "—", "否", "—", "外键→t_department(id) RESTRICT", "外键自动索引", "出诊科室（冗余，便于按科室查询）"),
             ("work_date", "DATE", "—", "否", "—", "—", "唯一 uk_sched 第 2 列；普通 idx_sched_date", "出诊日期"),
             ("period", "TINYINT", "—", "否", "—", "—", "唯一 uk_sched 第 3 列", "时段：1 上午 2 下午"),
             ("max_num", "INT", "—", "否", "20", "—", "—", "号源总数"),
             ("fee", "DECIMAL", "8,2", "否", "10.00", "—", "—", "本班次挂号费"),
             ("status", "TINYINT", "—", "否", "1", "—", "—", "1 正常出诊 0 停诊"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_slot", cn="号源表（并发控制核心）", rows_init=1260,
         cons="主键：id（自增）｜ 唯一索引：uk_slot(schedule_id, seq_no) ｜ 普通索引：idx_slot_query(doctor_id, work_date, period, status) ｜ 外键：fk_slot_sched(schedule_id)→t_schedule(id) CASCADE；fk_slot_doctor(doctor_id)→t_doctor(id)、fk_slot_dept(dept_id)→t_department(id)，RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "号源主键"),
             ("schedule_id", "INT", "—", "否", "—", "外键→t_schedule(id) CASCADE", "唯一 uk_slot 第 1 列（外键索引）", "所属排班（排班删除时级联删号源）"),
             ("doctor_id", "INT", "—", "否", "—", "外键→t_doctor(id) RESTRICT", "普通 idx_slot_query 第 1 列", "医生（冗余，减少 JOIN）"),
             ("dept_id", "INT", "—", "否", "—", "外键→t_department(id) RESTRICT", "外键自动索引", "科室（冗余）"),
             ("work_date", "DATE", "—", "否", "—", "—", "普通 idx_slot_query 第 2 列", "就诊日期（快照）"),
             ("period", "TINYINT", "—", "否", "—", "—", "普通 idx_slot_query 第 3 列", "时段：1 上午 2 下午"),
             ("seq_no", "INT", "—", "否", "—", "—", "唯一 uk_slot 第 2 列", "号序，从 1 开始"),
             ("fee", "DECIMAL", "8,2", "否", "—", "—", "—", "挂号费快照"),
             ("status", "TINYINT", "—", "否", "0", "—", "普通 idx_slot_query 第 4 列", "0 可用 1 已预约 2 已就诊 3 停诊"),
             ("version", "INT", "—", "否", "0", "—", "—", "乐观锁版本号（CAS 扣号条件）"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_patient", cn="就诊人表", rows_init=7,
         cons="主键：id（自增）｜ 普通索引：idx_patient_user(user_id) ｜ 外键：fk_patient_user(user_id)→t_user(id) RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "就诊人主键"),
             ("user_id", "INT", "—", "否", "—", "外键→t_user(id) RESTRICT", "普通 idx_patient_user（外键索引）", "所属账号（一个账号可绑定多位家人）"),
             ("name", "VARCHAR", "32", "否", "—", "—", "—", "就诊人姓名"),
             ("id_card", "VARCHAR", "18", "否", "—", "—", "—", "身份证号（实名核验）"),
             ("gender", "TINYINT", "—", "是", "0", "—", "—", "性别：0 未知 1 男 2 女"),
             ("birth", "DATE", "—", "是", "NULL", "—", "—", "出生日期"),
             ("phone", "VARCHAR", "11", "是", "NULL", "—", "—", "联系电话"),
             ("relation", "VARCHAR", "10", "是", "'本人'", "—", "—", "与账号关系：本人／父母／子女／家属"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_appointment", cn="预约挂号单表（业务主表）", rows_init=8,
         cons="主键：id（自增）｜ 唯一索引：uk_appt_order(order_no)、uk_appt_slot(slot_id) ｜ 普通索引：idx_appt_user(user_id)、idx_appt_date(work_date, status) ｜ 外键 5 个：user_id→t_user、patient_id→t_patient、doctor_id→t_doctor、dept_id→t_department、slot_id→t_slot，均 RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "预约单主键"),
             ("order_no", "VARCHAR", "32", "否", "—", "—", "唯一 uk_appt_order", "预约流水号 GH+日期+序号"),
             ("user_id", "INT", "—", "否", "—", "外键→t_user(id) RESTRICT", "普通 idx_appt_user（外键索引）", "下单账号"),
             ("patient_id", "INT", "—", "否", "—", "外键→t_patient(id) RESTRICT", "外键自动索引", "就诊人（与实际看病的人对应）"),
             ("doctor_id", "INT", "—", "否", "—", "外键→t_doctor(id) RESTRICT", "外键自动索引", "预约医生"),
             ("dept_id", "INT", "—", "否", "—", "外键→t_department(id) RESTRICT", "外键自动索引", "预约科室（快照）"),
             ("slot_id", "INT", "—", "否", "—", "外键→t_slot(id) RESTRICT", "唯一 uk_appt_slot（外键索引）", "占用号源（一个号只能被一张单占用）"),
             ("work_date", "DATE", "—", "否", "—", "—", "普通 idx_appt_date 第 1 列", "就诊日期（快照）"),
             ("period", "TINYINT", "—", "否", "—", "—", "普通 idx_appt_date 第 2 列（前缀外）", "时段快照：1 上午 2 下午"),
             ("seq_no", "INT", "—", "否", "—", "—", "—", "号序快照"),
             ("fee", "DECIMAL", "8,2", "否", "—", "—", "—", "挂号费快照"),
             ("status", "VARCHAR", "12", "否", "'BOOKED'", "—", "—", "BOOKED / VISITED / FINISHED / CANCELLED / NO_SHOW"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "下单时间"),
             ("visit_time", "DATETIME", "—", "是", "NULL", "—", "—", "接诊时间"),
             ("cancel_time", "DATETIME", "—", "是", "NULL", "—", "—", "取消时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_medical_record", cn="接诊记录表", rows_init=5,
         cons="主键：id（自增）｜ 唯一索引：uk_record_appt(appointment_id) ｜ 外键：fk_record_appt(appointment_id)→t_appointment(id)、fk_record_patient(patient_id)→t_patient(id)、fk_record_doctor(doctor_id)→t_doctor(id)，均 RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "病历主键"),
             ("appointment_id", "INT", "—", "否", "—", "外键→t_appointment(id) RESTRICT", "唯一 uk_record_appt（外键索引）", "对应预约单（1:1）"),
             ("patient_id", "INT", "—", "否", "—", "外键→t_patient(id) RESTRICT", "外键自动索引", "就诊人"),
             ("doctor_id", "INT", "—", "否", "—", "外键→t_doctor(id) RESTRICT", "外键自动索引", "接诊医生"),
             ("chief", "VARCHAR", "500", "是", "NULL", "—", "—", "主诉"),
             ("diagnosis", "VARCHAR", "500", "是", "NULL", "—", "—", "诊断"),
             ("advice", "VARCHAR", "500", "是", "NULL", "—", "—", "医嘱"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_prescription", cn="处方主表", rows_init=5,
         cons="主键：id（自增）｜ 普通索引：idx_presc_record(record_id) ｜ 外键 4 个：record_id→t_medical_record(id)、appointment_id→t_appointment(id)、patient_id→t_patient(id)、doctor_id→t_doctor(id)，均 RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "处方主键"),
             ("record_id", "INT", "—", "否", "—", "外键→t_medical_record(id) RESTRICT", "普通 idx_presc_record（外键索引）", "对应病历"),
             ("appointment_id", "INT", "—", "否", "—", "外键→t_appointment(id) RESTRICT", "外键自动索引", "对应预约单"),
             ("patient_id", "INT", "—", "否", "—", "外键→t_patient(id) RESTRICT", "外键自动索引", "就诊人"),
             ("doctor_id", "INT", "—", "否", "—", "外键→t_doctor(id) RESTRICT", "外键自动索引", "开方医生"),
             ("total_amount", "DECIMAL", "10,2", "否", "0.00", "—", "—", "处方药品总金额"),
             ("status", "TINYINT", "—", "否", "0", "—", "—", "0 未缴费 1 已缴费"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_prescription_item", cn="处方明细表", rows_init=9,
         cons="主键：id（自增）｜ 普通索引：idx_item_presc(prescription_id) ｜ 外键：fk_item_presc(prescription_id)→t_prescription(id) ON DELETE CASCADE",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "明细主键"),
             ("prescription_id", "INT", "—", "否", "—", "外键→t_prescription(id) CASCADE", "普通 idx_item_presc（外键索引）", "所属处方主表（主从明细）"),
             ("drug_name", "VARCHAR", "100", "否", "—", "—", "—", "药品名称"),
             ("spec", "VARCHAR", "50", "是", "NULL", "—", "—", "规格"),
             ("quantity", "INT", "—", "否", "1", "—", "—", "数量"),
             ("unit_price", "DECIMAL", "8,2", "否", "0.00", "—", "—", "单价"),
             ("amount", "DECIMAL", "10,2", "否", "0.00", "—", "—", "金额（数量 × 单价）"),
             ("usage_desc", "VARCHAR", "200", "是", "NULL", "—", "—", "用法用量"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_bill", cn="收费单表", rows_init=13,
         cons="主键：id（自增）｜ 唯一索引：uk_bill_no(bill_no) ｜ 普通索引：idx_bill_patient(patient_id)、idx_bill_status(pay_status) ｜ 外键：fk_bill_appt(appointment_id)→t_appointment(id)、fk_bill_patient(patient_id)→t_patient(id)，均 RESTRICT",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "收费单主键"),
             ("bill_no", "VARCHAR", "32", "否", "—", "—", "唯一 uk_bill_no", "收费单号 SF+日期+序号"),
             ("appointment_id", "INT", "—", "是", "NULL", "外键→t_appointment(id) RESTRICT", "外键自动索引", "关联预约单（允许空，预留其他收费）"),
             ("patient_id", "INT", "—", "否", "—", "外键→t_patient(id) RESTRICT", "普通 idx_bill_patient（外键索引）", "就诊人"),
             ("type", "VARCHAR", "16", "否", "—", "—", "—", "REG 挂号费 / PRESCRIPTION 处方费"),
             ("amount", "DECIMAL", "10,2", "否", "—", "—", "—", "金额（服务端计算）"),
             ("pay_status", "TINYINT", "—", "否", "0", "—", "普通 idx_bill_status", "0 未缴 1 已缴 2 已退"),
             ("pay_way", "VARCHAR", "10", "是", "NULL", "—", "—", "CASH / ALIPAY / WECHAT（患者自选）"),
             ("pay_time", "DATETIME", "—", "是", "NULL", "—", "—", "缴费时间"),
             ("invoice_no", "VARCHAR", "32", "是", "NULL", "—", "—", "发票号"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
    dict(name="t_login_log", cn="登录日志表", rows_init=7,
         cons="主键：id（自增）｜ 普通索引：idx_log_time(login_time) ｜ 外键：fk_log_user(user_id)→t_user(id) ON DELETE SET NULL",
         fields=[
             ("id", "INT", "—", "否", "自增", "主键 PK", "PRIMARY", "日志主键"),
             ("user_id", "INT", "—", "是", "NULL", "外键→t_user(id) SET NULL", "外键自动索引", "登录账号 id（登录失败可为空）"),
             ("username", "VARCHAR", "32", "否", "—", "—", "—", "登录输入的账号"),
             ("ip", "VARCHAR", "50", "是", "NULL", "—", "—", "客户端 IP"),
             ("result", "VARCHAR", "10", "否", "—", "—", "—", "SUCCESS / FAIL"),
             ("login_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "普通 idx_log_time", "登录时间"),
             ("create_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP", "—", "—", "创建时间"),
             ("update_time", "DATETIME", "—", "否", "CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP", "—", "—", "更新时间（自动刷新）"),
         ]),
]

FK_LIST = [
    ("fk_doctor_user", "t_doctor.user_id", "t_user.id", "RESTRICT", "医生档案对应登录账号（1:1）"),
    ("fk_doctor_dept", "t_doctor.dept_id", "t_department.id", "RESTRICT", "医生归属科室"),
    ("fk_sched_doctor", "t_schedule.doctor_id", "t_doctor.id", "RESTRICT", "排班属于医生"),
    ("fk_sched_dept", "t_schedule.dept_id", "t_department.id", "RESTRICT", "排班归属科室"),
    ("fk_slot_sched", "t_slot.schedule_id", "t_schedule.id", "CASCADE", "号源从属排班（删排班级联删号源）"),
    ("fk_slot_doctor", "t_slot.doctor_id", "t_doctor.id", "RESTRICT", "号源冗余医生"),
    ("fk_slot_dept", "t_slot.dept_id", "t_department.id", "RESTRICT", "号源冗余科室"),
    ("fk_patient_user", "t_patient.user_id", "t_user.id", "RESTRICT", "就诊人属于账号"),
    ("fk_appt_user", "t_appointment.user_id", "t_user.id", "RESTRICT", "预约单下单账号"),
    ("fk_appt_patient", "t_appointment.patient_id", "t_patient.id", "RESTRICT", "预约单对应就诊人"),
    ("fk_appt_doctor", "t_appointment.doctor_id", "t_doctor.id", "RESTRICT", "预约单对应医生"),
    ("fk_appt_dept", "t_appointment.dept_id", "t_department.id", "RESTRICT", "预约单对应科室"),
    ("fk_appt_slot", "t_appointment.slot_id", "t_slot.id", "RESTRICT", "预约单占用号源（uk_appt_slot 唯一）"),
    ("fk_record_appt", "t_medical_record.appointment_id", "t_appointment.id", "RESTRICT", "病历对应预约单（1:1）"),
    ("fk_record_patient", "t_medical_record.patient_id", "t_patient.id", "RESTRICT", "病历对应就诊人"),
    ("fk_record_doctor", "t_medical_record.doctor_id", "t_doctor.id", "RESTRICT", "病历对应接诊医生"),
    ("fk_presc_record", "t_prescription.record_id", "t_medical_record.id", "RESTRICT", "处方对应病历"),
    ("fk_presc_appt", "t_prescription.appointment_id", "t_appointment.id", "RESTRICT", "处方对应预约单"),
    ("fk_presc_patient", "t_prescription.patient_id", "t_patient.id", "RESTRICT", "处方对应就诊人"),
    ("fk_presc_doctor", "t_prescription.doctor_id", "t_doctor.id", "RESTRICT", "处方对应开方医生"),
    ("fk_item_presc", "t_prescription_item.prescription_id", "t_prescription.id", "CASCADE", "处方明细从属处方（主从表）"),
    ("fk_bill_appt", "t_bill.appointment_id", "t_appointment.id", "RESTRICT", "收费单关联预约单"),
    ("fk_bill_patient", "t_bill.patient_id", "t_patient.id", "RESTRICT", "收费单对应就诊人"),
    ("fk_log_user", "t_login_log.user_id", "t_user.id", "SET NULL", "登录日志关联账号（删账号保留日志）"),
]

NORMAL_IDX = [
    ("idx_user_role", "t_user(role)", "按角色筛选账号"),
    ("idx_dept_parent", "t_department(parent_id)", "按父科室查子科室，构造科室树"),
    ("idx_doctor_dept", "t_doctor(dept_id)", "查科室下医生（同时作为 fk_doctor_dept 外键索引）"),
    ("idx_sched_date", "t_schedule(work_date)", "按日期查排班"),
    ("idx_slot_query", "t_slot(doctor_id, work_date, period, status)", "患者端查某医生某天某半天可用号（联合索引覆盖余号查询）"),
    ("idx_patient_user", "t_patient(user_id)", "查某账号下的全部就诊人（同时作为 fk_patient_user 外键索引）"),
    ("idx_appt_user", "t_appointment(user_id)", "「我的预约」按账号分页查询（同时作为 fk_appt_user 外键索引）"),
    ("idx_appt_date", "t_appointment(work_date, status)", "医生工作台按日期+状态查候诊列表、爽约批量处理"),
    ("idx_presc_record", "t_prescription(record_id)", "按病历查处方（同时作为 fk_presc_record 外键索引）"),
    ("idx_item_presc", "t_prescription_item(prescription_id)", "查处方明细（同时作为 fk_item_presc 外键索引）"),
    ("idx_bill_patient", "t_bill(patient_id)", "查某就诊人账单（同时作为 fk_bill_patient 外键索引）"),
    ("idx_bill_status", "t_bill(pay_status)", "后台收费管理按缴费状态筛选"),
    ("idx_log_time", "t_login_log(login_time)", "按时间倒序查登录日志"),
]

UNIQUE_IDX = [
    ("uk_user_username", "t_user(username)", "登录账号唯一，注册并发时防重复"),
    ("uk_dept_code", "t_department(code)", "科室编码唯一"),
    ("uk_doctor_user", "t_doctor(user_id)", "一个账号只能对应一个医生档案（1:1）"),
    ("uk_sched", "t_schedule(doctor_id, work_date, period)", "同一医生同一天同一时段只能排一次班，防止重复点「生成号源」出双份"),
    ("uk_slot", "t_slot(schedule_id, seq_no)", "同一排班下号序唯一，杜绝重复号源"),
    ("uk_appt_order", "t_appointment(order_no)", "预约流水号唯一"),
    ("uk_appt_slot", "t_appointment(slot_id)", "一个号源只能被一张预约单占用（并发控制最后一道闸）"),
    ("uk_record_appt", "t_medical_record(appointment_id)", "一个预约单只能有一条接诊记录（1:1）"),
    ("uk_bill_no", "t_bill(bill_no)", "收费单号唯一"),
]


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build():
    out = []
    A = out.append
    A('<h2>3.3 数据库设计</h2>')
    A('<p>共 12 张表，全部 InnoDB + utf8mb4，建库脚本为 <b>16-医院门诊预约挂号系统-db.sql</b>（与 <span class="code">sql/hospital_registration.sql</span> 内容一致）。设计时遵循四条约定：① 主键统一自增 INT，业务单号另设唯一索引（对外展示、不参与关联）；② 金额一律 DECIMAL（不用 double，避免浮点误差）；③ 状态用 TINYINT／定长 VARCHAR 存枚举，不存中文；④ <b>每张表统一带 create_time、update_time</b>（DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP；update_time 带 ON UPDATE CURRENT_TIMESTAMP，记录变更时自动刷新）。全库共 <b>24 个外键约束</b>，E-R 图与各表字段清单逐一对应。</p>')

    # 3.3.1
    A('<h3>3.3.1 数据表清单</h3>')
    A('<table>')
    A('<tr><th style="width:6%">序号</th><th style="width:19%">表名</th><th style="width:14%">中文名</th><th>说明</th><th style="width:12%">脚本初始行数</th></tr>')
    descs = {
        "t_user": "三角色共用，role 区分；密码加盐 MD5",
        "t_department": "parent_id 自关联形成科室树（根=0）",
        "t_doctor": "user_id 一对一绑账号，dept_id 归属科室",
        "t_schedule": "uk(doctor_id, work_date, period) 防重复排班",
        "t_slot": "逐号记录，status + version 支撑 CAS 扣号",
        "t_patient": "实名档案，与账号一对多",
        "t_appointment": "业务主表，uk_appt_slot 兜底并发",
        "t_medical_record": "一个预约单一条（uk_record_appt）",
        "t_prescription": "记录处方总额与缴费状态",
        "t_prescription_item": "一行一种药品（处方主从明细）",
        "t_bill": "挂号费与处方费统一缴费、发票",
        "t_login_log": "登录成功／失败留痕",
    }
    for i, t in enumerate(TABLES, 1):
        A('<tr><td class="c">%d</td><td>%s</td><td>%s</td><td>%s</td><td class="c">%d</td></tr>'
          % (i, t["name"], t["cn"].split("（")[0], descs[t["name"]], t["rows_init"]))
    A('</table>')
    A('<p>建库脚本末尾会逐表打印行数，12 张表初始数据均不少于 5 条（上表最后一列）；表名以本清单为准，排班表为 <b>t_schedule</b>（不存在 t_schedule_medical）。</p>')

    # E-R
    A('<h3>3.3.2 E-R 图与关系基数</h3>')
    A('<div class="fig"><img src="figs/fig3-2_er.png" width="600"/></div>')
    A('<p class="cap">图 3.2　数据库 E-R 图（12 张表；乌鸦脚=多端 n，单竖线=一端 1；橙色标签写明 1:1 / 1:n / m:n）</p>')
    A('<p class="noindent"><b>基数约定：</b>1:1 = 用户—医生账号（uk_doctor_user）、预约单—号源（uk_appt_slot）、预约单—病历（uk_record_appt）；1:n = 科室→医生/排班、排班→号源、医生→预约单、就诊人→预约单、预约单→收费单、病历→处方→处方明细；m:n = 就诊人—医生（经 t_appointment 拆成两个 1:n）、处方—药品（经 t_prescription_item 以明细方式记录）；t_department.parent_id 为 1:n 自关联（根科室用 0，逻辑关联未加外键）。</p>')

    # 3.3.3 字段设计
    A('<h3>3.3.3 数据表字段设计（12 张表逐一列出）</h3>')
    A('<p>每张表上方标注该表的主键、唯一索引、普通索引与外键；字段表中「主/外键」列标出 PK／FK，「索引」列标出该字段参与的索引。</p>')
    for i, t in enumerate(TABLES, 1):
        A('<p class="noindent tbl-cap"><b>表 3-%d　%s　%s</b><br/><span class="keys">%s</span></p>'
          % (i, t["name"], t["cn"], esc(t["cons"])))
        A('<table class="ft">')
        A('<tr><th style="width:12%">字段名</th><th style="width:12%">类型(长度)</th><th style="width:5%">允许空</th>'
          '<th style="width:18%">默认值</th><th style="width:15%">主/外键</th><th style="width:16%">索引</th>'
          '<th>说明</th></tr>')
        for field, typ, length, null, default, key, idx, desc in t['fields']:
            tl = typ if length in ('—', '') else '%s(%s)' % (typ, length)
            k = key.replace('主键 PK', '主键').replace('外键→', 'FK→').replace('(id)', '.id')
            for suf in (' RESTRICT', ' CASCADE', ' SET NULL'):
                k = k.replace(suf, '')
            if 'CASCADE' in key:
                k += '（级联）'
            j = (idx.replace('唯一 ', 'UK ').replace('普通 ', 'IDX ')
                    .replace('（外键索引）', '').replace('外键自动索引', 'FK 索引')
                    .replace(' 第 ', ' 第').replace(' 列', '列'))
            row = (field, tl, null, default, k, j, desc)
            A('<tr><td>%s</td><td>%s</td><td class="c">%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
              % tuple(esc(x) for x in row))
        A('</table>')

    # 3.3.4 索引与外键说明
    A('<h3>3.3.4 索引与外键设计说明</h3>')
    A('<p><b>（1）唯一索引（9 个）：</b>除主键外，业务唯一性全部由数据库唯一索引兜底，应用层先查只是提示、不能替代约束。</p>')
    A('<table><tr><th style="width:18%">索引名</th><th style="width:34%">表（列）</th><th>作用</th></tr>')
    for n, cols, why in UNIQUE_IDX:
        A('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(n), esc(cols), esc(why)))
    A('</table>')
    A('<p><b>（2）普通索引（13 个）：</b>覆盖各表高频查询条件；外键列未手工建索引的，InnoDB 自动创建外键索引（如 t_schedule.dept_id、t_appointment.patient_id / doctor_id / dept_id、t_medical_record.patient_id / doctor_id、t_prescription.appointment_id / patient_id / doctor_id、t_bill.appointment_id、t_slot.dept_id、t_login_log.user_id）。</p>')
    A('<table><tr><th style="width:18%">索引名</th><th style="width:34%">表（列）</th><th>使用场景</th></tr>')
    for n, cols, why in NORMAL_IDX:
        A('<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (esc(n), esc(cols), esc(why)))
    A('</table>')
    A('<p><b>（3）外键约束（24 个）：</b>删除策略按业务语义选择——主从明细（号源→排班、处方明细→处方）用 CASCADE；登录日志用 SET NULL 保留审计记录；其余一律 RESTRICT（存在引用则拒绝删除，删除科室／医生／排班前 Service 层先做引用检查并给出友好提示）。</p>')
    A('<table><tr><th style="width:5%">#</th><th style="width:17%">外键名</th><th style="width:22%">子表.列</th><th style="width:18%">父表.列</th><th style="width:11%">ON DELETE</th><th>说明</th></tr>')
    for i, (n, c, p, del_, why) in enumerate(FK_LIST, 1):
        A('<tr><td class="c">%d</td><td>%s</td><td>%s</td><td>%s</td><td class="c">%s</td><td>%s</td></tr>'
          % (i, esc(n), esc(c), esc(p), del_, esc(why)))
    A('</table>')
    A('<p><b>（4）答辩常问：4 个关键索引为什么必须有。</b>uk_slot 防止同一班次生成重复号序；uk_sched 防止同一医生同一天同一时段被排两次班（否则点两次「新增排班」就出双份号源）；uk_appt_slot 是并发控制的最后一道闸——即使应用层判断全部失效，数据库也不会让一个号被两张单占用；idx_slot_query(doctor_id, work_date, period, status) 让患者端「查某医生某天某半天的可用号」走索引而不是全表扫。</p>')

    return "\n".join(out) + "\n\n"


def main():
    s = open(HTML, encoding="utf-8").read()
    a = s.index("<h2>3.3 数据库设计</h2>")
    b = s.index("<h2>3.4 类图</h2>")
    new = build()
    s = s[:a] + new + s[b:]

    # CSS：字段表样式
    css_add = ('  table.ft { font-size: 8.5pt; }\n'
               '  table.ft th, table.ft td { padding: 2.5pt 4pt; }\n'
               '  p.tbl-cap { margin: 12pt 0 3pt; font-size: 10.5pt; }\n'
               '  .keys { font-size: 9pt; color: #222; }\n')
    if "table.ft" not in s:
        s = s.replace("  ul, ol { margin: 6pt 0 6pt 0; }", css_add + "  ul, ol { margin: 6pt 0 6pt 0; }")

    # 图号顺延：原 3.2 类图 -> 3.3，原 3.3/3.4 时序 -> 3.4/3.5，原 3.5~3.8 原型 -> 3.6~3.9
    # 从后往前替换，避免串号
    reps = [
        ('figs/fig3-8_proto_stat.png', 'figs/fig3-9_proto_stat.png'),
        ('图 3.8　后台统计看板原型', '图 3.9　后台统计看板原型'),
        ('figs/fig3-7_proto_schedule.png', 'figs/fig3-8_proto_schedule.png'),
        ('图 3.7　排班与余号选择原型', '图 3.8　排班与余号选择原型'),
        ('figs/fig3-6_proto_depts.png', 'figs/fig3-7_proto_depts.png'),
        ('图 3.6　患者端科室选择原型', '图 3.7　患者端科室选择原型'),
        ('figs/fig3-5_proto_login.png', 'figs/fig3-6_proto_login.png'),
        ('图 3.5　登录页原型', '图 3.6　登录页原型'),
        ('figs/fig3-4_seq_visit.png', 'figs/fig3-5_seq_visit.png'),
        ('图 3.4　接诊与开处方时序图', '图 3.5　接诊与开处方时序图'),
        ('figs/fig3-3_seq_book.png', 'figs/fig3-4_seq_book.png'),
        ('图 3.3　预约挂号时序图', '图 3.4　预约挂号时序图'),
        ('figs/fig3-2_class.png', 'figs/fig3-3_class.png'),
        ('图 3.2　核心类图', '图 3.3　核心类图'),
    ]
    for old, new_ in reps:
        if old in s:
            assert s.count(old) == 1, "图片/图号替换锚点异常: %s (%d)" % (old, s.count(old))
            s = s.replace(old, new_)
    open(HTML, "w", encoding="utf-8").write(s)
    print("3.3 节已重写；表 3- 出现次数:", s.count("tbl-cap"), "| fig3-2_er:", s.count("fig3-2_er"))


if __name__ == "__main__":
    main()
