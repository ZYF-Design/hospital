-- =====================================================================
-- 医院门诊预约挂号系统  建库脚本
-- 技术栈：MySQL 8.0+ / InnoDB / utf8mb4
-- 约束：12 张表共 24 个外键约束（ER 图可直接连出关系线）；每表均含 create_time / update_time
-- 初始数据：12 张表每表 >= 5 条（末尾逐表打印行数）
-- 执行方式：Navicat 里新建查询，全选执行；或命令行 source 本文件
-- =====================================================================
-- !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
-- 【安全提示 · 执行前必读】
-- 1) 本脚本是「全新建库」脚本：下一句会执行 DROP DATABASE IF EXISTS hospital_registration，
--    直接删除同名库中的全部表与已有数据！
-- 2) 如果本机已有 hospital_registration 库（例如正在使用的演示库/他人共用库），
--    请先备份：  mysqldump -u root -p hospital_registration > backup_hospital_registration.sql
--    或把本文件里所有 hospital_registration 改成新库名（如 hospital_registration_new）后再执行。
-- 3) MySQL 8.0 严格模式下执行；脚本末尾会逐表打印初始数据行数，便于核对。
-- !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

DROP DATABASE IF EXISTS hospital_registration;
CREATE DATABASE hospital_registration
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;
USE hospital_registration;

-- ---------------------------------------------------------------------
-- 1. 用户表：三类角色共用一张表，用 role 字段区分（基础能力 1）
--    密码不存明文：MD5(明文 + ":" + 用户名) 加盐，见 MD5Util
-- ---------------------------------------------------------------------
CREATE TABLE t_user (
    id          INT           NOT NULL AUTO_INCREMENT COMMENT '主键',
    username    VARCHAR(32)   NOT NULL                COMMENT '登录账号',
    password    CHAR(32)      NOT NULL                COMMENT '密码（加盐MD5，32位）',
    real_name   VARCHAR(32)   NOT NULL                COMMENT '真实姓名',
    phone       VARCHAR(11)   DEFAULT NULL            COMMENT '手机号',
    id_card     VARCHAR(18)   DEFAULT NULL            COMMENT '身份证号',
    gender      TINYINT       DEFAULT 0               COMMENT '性别：0未知 1男 2女',
    role        VARCHAR(16)   NOT NULL                COMMENT '角色：PATIENT患者/DOCTOR医生/ADMIN挂号员',
    status      TINYINT       NOT NULL DEFAULT 1      COMMENT '状态：1正常 0禁用',
    avatar      VARCHAR(200)  DEFAULT NULL            COMMENT '头像相对路径',
    create_time DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_user_username (username),           -- 账号唯一：注册并发时防重复
    KEY idx_user_role (role)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '用户表';

-- ---------------------------------------------------------------------
-- 2. 科室表：parent_id 自关联，支持「一级科室—二级科室」树形展示
-- ---------------------------------------------------------------------
CREATE TABLE t_department (
    id        INT          NOT NULL AUTO_INCREMENT,
    parent_id INT          NOT NULL DEFAULT 0 COMMENT '父科室，0 表示一级科室',
    name      VARCHAR(50)  NOT NULL           COMMENT '科室名称',
    code      VARCHAR(20)  DEFAULT NULL       COMMENT '科室编码',
    location  VARCHAR(100) DEFAULT NULL       COMMENT '位置（楼层诊区）',
    intro     VARCHAR(500) DEFAULT NULL       COMMENT '科室简介',
    sort_no   INT          NOT NULL DEFAULT 0 COMMENT '排序号',
    status    TINYINT      NOT NULL DEFAULT 1 COMMENT '1启用 0停用',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_dept_code (code),
    KEY idx_dept_parent (parent_id)
    -- 注意：parent_id 根科室用 0 作哨兵值，0 不在 t_department.id 中，
    -- 所以自关联没加 FOREIGN KEY；其余 12 张表共 24 个外键见各表定义
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '科室表';

-- ---------------------------------------------------------------------
-- 3. 医生表：user_id 关联登录账号，dept_id 归属科室
-- ---------------------------------------------------------------------
CREATE TABLE t_doctor (
    id        INT          NOT NULL AUTO_INCREMENT,
    user_id   INT          NOT NULL           COMMENT '对应 t_user.id（角色 DOCTOR）',
    dept_id   INT          NOT NULL           COMMENT '所属科室',
    name      VARCHAR(32)  NOT NULL           COMMENT '医生姓名',
    title     VARCHAR(20)  DEFAULT NULL       COMMENT '职称：主任医师/副主任医师/主治医师/住院医师',
    specialty VARCHAR(200) DEFAULT NULL       COMMENT '擅长方向',
    intro     VARCHAR(500) DEFAULT NULL       COMMENT '医生简介',
    avatar    VARCHAR(200) DEFAULT NULL       COMMENT '照片相对路径',
    reg_fee   DECIMAL(8,2) NOT NULL DEFAULT 10.00 COMMENT '挂号费（默认号源价格）',
    status    TINYINT      NOT NULL DEFAULT 1 COMMENT '1出诊中 0停诊',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_doctor_user (user_id),
    KEY idx_doctor_dept (dept_id),
    CONSTRAINT fk_doctor_user FOREIGN KEY (user_id) REFERENCES t_user (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_doctor_dept FOREIGN KEY (dept_id) REFERENCES t_department (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '医生表';

-- ---------------------------------------------------------------------
-- 4. 排班表（出诊安排）：一个医生一天分上午/下午两个班次
--    唯一索引 uk_sched 的作用：防止同一医生同一天同一时段被重复排班
--    ——这是答辩常问点，缺了它「生成号源」按钮点两次就会出双份号源
-- ---------------------------------------------------------------------
CREATE TABLE t_schedule (
    id        INT          NOT NULL AUTO_INCREMENT,
    doctor_id INT          NOT NULL,
    dept_id   INT          NOT NULL,
    work_date DATE         NOT NULL COMMENT '出诊日期',
    period    TINYINT      NOT NULL COMMENT '时段：1上午 2下午',
    max_num   INT          NOT NULL DEFAULT 20 COMMENT '号源总数',
    fee       DECIMAL(8,2) NOT NULL DEFAULT 10.00 COMMENT '本班次挂号费',
    status    TINYINT      NOT NULL DEFAULT 1 COMMENT '1正常出诊 0停诊',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_sched (doctor_id, work_date, period),
    KEY idx_sched_date (work_date),
    CONSTRAINT fk_sched_doctor FOREIGN KEY (doctor_id) REFERENCES t_doctor (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_sched_dept FOREIGN KEY (dept_id) REFERENCES t_department (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '医生排班表';

-- ---------------------------------------------------------------------
-- 5. 号源表：一个排班生成 N 条号源记录（逐号可追踪）
--    status：0可用 1已预约 2已就诊 3停诊
--    version：乐观锁版本号，扣号时 version 参与条件，便于演示并发控制
--    uk_slot：同一排班下号序唯一，杜绝重复号源
-- ---------------------------------------------------------------------
CREATE TABLE t_slot (
    id          INT          NOT NULL AUTO_INCREMENT,
    schedule_id INT          NOT NULL,
    doctor_id   INT          NOT NULL,
    dept_id     INT          NOT NULL,
    work_date   DATE         NOT NULL,
    period      TINYINT      NOT NULL,
    seq_no      INT          NOT NULL COMMENT '号序，从 1 开始',
    fee         DECIMAL(8,2) NOT NULL,
    status      TINYINT      NOT NULL DEFAULT 0 COMMENT '0可用 1已预约 2已就诊 3停诊',
    version     INT          NOT NULL DEFAULT 0,
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_slot (schedule_id, seq_no),
    KEY idx_slot_query (doctor_id, work_date, period, status),
    CONSTRAINT fk_slot_sched FOREIGN KEY (schedule_id) REFERENCES t_schedule (id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    CONSTRAINT fk_slot_doctor FOREIGN KEY (doctor_id) REFERENCES t_doctor (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_slot_dept FOREIGN KEY (dept_id) REFERENCES t_department (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '号源表';

-- ---------------------------------------------------------------------
-- 6. 就诊人表：实名信息与账号分离，一个账号可绑定多个就诊人（家人）
-- ---------------------------------------------------------------------
CREATE TABLE t_patient (
    id          INT         NOT NULL AUTO_INCREMENT,
    user_id     INT         NOT NULL COMMENT '所属账号',
    name        VARCHAR(32) NOT NULL COMMENT '就诊人姓名',
    id_card     VARCHAR(18) NOT NULL COMMENT '身份证号（实名核验）',
    gender      TINYINT     DEFAULT 0,
    birth       DATE        DEFAULT NULL,
    phone       VARCHAR(11) DEFAULT NULL,
    relation    VARCHAR(10) DEFAULT '本人' COMMENT '与账号关系',
    create_time DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    KEY idx_patient_user (user_id),
    CONSTRAINT fk_patient_user FOREIGN KEY (user_id) REFERENCES t_user (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '就诊人表';

-- ---------------------------------------------------------------------
-- 7. 预约单表：业务主表，状态链 BOOKED→VISITED→FINISHED
--                                   ↘CANCELLED
--                                   ↘NO_SHOW
--    uk_appt_slot 是并发控制的最后一道闸：即使应用层判断漏掉，
--    数据库也保证「一个号源只能被一张预约单占用」
-- ---------------------------------------------------------------------
CREATE TABLE t_appointment (
    id          INT          NOT NULL AUTO_INCREMENT,
    order_no    VARCHAR(32)  NOT NULL COMMENT '预约流水号',
    user_id     INT          NOT NULL COMMENT '下单账号',
    patient_id  INT          NOT NULL COMMENT '就诊人',
    doctor_id   INT          NOT NULL,
    dept_id     INT          NOT NULL,
    slot_id     INT          NOT NULL COMMENT '占用的号源',
    work_date   DATE         NOT NULL,
    period      TINYINT      NOT NULL,
    seq_no      INT          NOT NULL,
    fee         DECIMAL(8,2) NOT NULL,
    status      VARCHAR(12)  NOT NULL DEFAULT 'BOOKED' COMMENT 'BOOKED已预约/VISITED已就诊/FINISHED已完成/CANCELLED已取消/NO_SHOW爽约',
    create_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    visit_time  DATETIME     DEFAULT NULL COMMENT '接诊时间',
    cancel_time DATETIME     DEFAULT NULL COMMENT '取消时间',
    update_time DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_appt_order (order_no),
    UNIQUE KEY uk_appt_slot (slot_id),
    KEY idx_appt_user (user_id),
    KEY idx_appt_date (work_date, status),
    CONSTRAINT fk_appt_user FOREIGN KEY (user_id) REFERENCES t_user (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_appt_patient FOREIGN KEY (patient_id) REFERENCES t_patient (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_appt_doctor FOREIGN KEY (doctor_id) REFERENCES t_doctor (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_appt_dept FOREIGN KEY (dept_id) REFERENCES t_department (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_appt_slot FOREIGN KEY (slot_id) REFERENCES t_slot (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '预约挂号单表';

-- ---------------------------------------------------------------------
-- 8. 接诊记录表：一个预约单对应一条记录
-- ---------------------------------------------------------------------
CREATE TABLE t_medical_record (
    id             INT          NOT NULL AUTO_INCREMENT,
    appointment_id INT          NOT NULL,
    patient_id     INT          NOT NULL,
    doctor_id      INT          NOT NULL,
    chief          VARCHAR(500) DEFAULT NULL COMMENT '主诉',
    diagnosis      VARCHAR(500) DEFAULT NULL COMMENT '诊断',
    advice         VARCHAR(500) DEFAULT NULL COMMENT '医嘱',
    create_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_record_appt (appointment_id),
    CONSTRAINT fk_record_appt FOREIGN KEY (appointment_id) REFERENCES t_appointment (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_record_patient FOREIGN KEY (patient_id) REFERENCES t_patient (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_record_doctor FOREIGN KEY (doctor_id) REFERENCES t_doctor (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '接诊记录表';

-- ---------------------------------------------------------------------
-- 9/10. 处方主从表：一次就诊一张处方，多行药品明细
-- ---------------------------------------------------------------------
CREATE TABLE t_prescription (
    id             INT          NOT NULL AUTO_INCREMENT,
    record_id      INT          NOT NULL,
    appointment_id INT          NOT NULL,
    patient_id     INT          NOT NULL,
    doctor_id      INT          NOT NULL,
    total_amount   DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    status         TINYINT      NOT NULL DEFAULT 0 COMMENT '0未缴费 1已缴费',
    create_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    KEY idx_presc_record (record_id),
    CONSTRAINT fk_presc_record FOREIGN KEY (record_id) REFERENCES t_medical_record (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_presc_appt FOREIGN KEY (appointment_id) REFERENCES t_appointment (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_presc_patient FOREIGN KEY (patient_id) REFERENCES t_patient (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_presc_doctor FOREIGN KEY (doctor_id) REFERENCES t_doctor (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '处方主表';

CREATE TABLE t_prescription_item (
    id              INT          NOT NULL AUTO_INCREMENT,
    prescription_id INT          NOT NULL,
    drug_name       VARCHAR(100) NOT NULL COMMENT '药品名称',
    spec            VARCHAR(50)  DEFAULT NULL COMMENT '规格',
    quantity        INT          NOT NULL DEFAULT 1,
    unit_price      DECIMAL(8,2) NOT NULL DEFAULT 0.00,
    amount          DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    usage_desc      VARCHAR(200) DEFAULT NULL COMMENT '用法用量',
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    KEY idx_item_presc (prescription_id),
    CONSTRAINT fk_item_presc FOREIGN KEY (prescription_id) REFERENCES t_prescription (id)
        ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '处方明细表';

-- ---------------------------------------------------------------------
-- 11. 收费单表：挂号费与处方费都落这里，统一缴费与发票
-- ---------------------------------------------------------------------
CREATE TABLE t_bill (
    id             INT          NOT NULL AUTO_INCREMENT,
    bill_no        VARCHAR(32)  NOT NULL COMMENT '收费单号',
    appointment_id INT          DEFAULT NULL,
    patient_id     INT          NOT NULL,
    type           VARCHAR(16)  NOT NULL COMMENT 'REG挂号费 PRESCRIPTION处方费',
    amount         DECIMAL(10,2) NOT NULL,
    pay_status     TINYINT      NOT NULL DEFAULT 0 COMMENT '0未缴 1已缴 2已退',
    pay_way        VARCHAR(10)  DEFAULT NULL COMMENT 'CASH/ALIPAY/WECHAT',
    pay_time       DATETIME     DEFAULT NULL,
    invoice_no     VARCHAR(32)  DEFAULT NULL COMMENT '发票号',
    create_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY uk_bill_no (bill_no),
    KEY idx_bill_patient (patient_id),
    KEY idx_bill_status (pay_status),
    CONSTRAINT fk_bill_appt FOREIGN KEY (appointment_id) REFERENCES t_appointment (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_bill_patient FOREIGN KEY (patient_id) REFERENCES t_patient (id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '收费单表';

-- ---------------------------------------------------------------------
-- 12. 登录日志表：由 Listener / 登录成功处写入（基础能力 7）
-- ---------------------------------------------------------------------
CREATE TABLE t_login_log (
    id         INT         NOT NULL AUTO_INCREMENT,
    user_id    INT         DEFAULT NULL,
    username   VARCHAR(32) NOT NULL,
    ip         VARCHAR(50) DEFAULT NULL,
    result     VARCHAR(10) NOT NULL COMMENT 'SUCCESS/FAIL',
    login_time DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    create_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    KEY idx_log_time (login_time),
    CONSTRAINT fk_log_user FOREIGN KEY (user_id) REFERENCES t_user (id)
        ON DELETE SET NULL ON UPDATE RESTRICT
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '登录日志表';

-- =====================================================================
--  初始数据（12 张表每表 ≥ 5 条，脚本末尾会逐表打印行数）
--  统一密码：123456（存储值是 MD5("123456:" + username)，规则见 MD5Util）
-- =====================================================================

-- 1) 用户表：10 条（管理员 1 + 医生账号 6 + 患者账号 3）
INSERT INTO t_user (id, username, password, real_name, phone, id_card, gender, role, status) VALUES
(1,  'admin',    '562a1b5583ae0170d5a78f0bc97b2cbe', '王挂号', '13900000001', '430101199001010011', 1, 'ADMIN',   1),
(2,  'zhaoyi',   'b918737095c47d7b3fb869518671e5ca', '赵一',   '13900000002', '430101198001010022', 1, 'DOCTOR',  1),
(3,  'qianer',   '17656f911f4d786e2b95c63b53d5aa21', '钱二',   '13900000003', '430101198202020033', 2, 'DOCTOR',  1),
(4,  'sunsan',   '7a30d00ede124c4dbd883cd235b99a85', '孙三',   '13900000004', '430101198303030044', 1, 'DOCTOR',  1),
(5,  'liwu',     '8125402e7b683af19ad743574462b4b8', '李四',   '13900000005', '430101198504040055', 2, 'DOCTOR',  1),
(6,  'patient1', '4d5a130511d02758557b08c64ea923c7', '张三',   '13900000011', '430101200001010066', 1, 'PATIENT', 1),
(7,  'patient2', 'cfff1ab0457d4df42a789bf4f3721537', '李梅',   '13900000012', '430101200102020077', 2, 'PATIENT', 1),
(8,  'patient3', '4f3e1b9026244208511ddcef2fb04a34', '王小虎', '13900000013', '430101199905050088', 1, 'PATIENT', 1),
(9,  'doctor5',  'a6593fa402d81761134cc1b5cac7a572', '周明',   '13900000006', '430101198606060066', 1, 'DOCTOR',  1),
(10, 'doctor6',  'cc95ccf1bab70bf5c2ed019fff4e85e7', '吴倩',   '13900000007', '430101198707070077', 2, 'DOCTOR',  1);

-- 2) 科室表：3 个一级科室 + 5 个二级科室 = 8 条
INSERT INTO t_department (id, parent_id, name, code, location, intro, sort_no, status) VALUES
(1, 0, '内科',   'NK',    '门诊楼 2 层', '以药物治疗为主，涵盖呼吸、消化、心血管等常见内科疾病。', 1, 1),
(2, 1, '呼吸内科', 'NK-HX', '门诊楼 2 层 201-205', '咳嗽、哮喘、肺部感染等呼吸系统疾病诊治。', 1, 1),
(3, 1, '消化内科', 'NK-XH', '门诊楼 2 层 206-210', '胃炎、胃溃疡、肝胆疾病等消化系统疾病诊治。', 2, 1),
(4, 0, '外科',   'WK',    '门诊楼 3 层', '以手术与创伤处理为主，含普外、骨科等。', 2, 1),
(5, 4, '普外科', 'WK-PW', '门诊楼 3 层 301-305', '阑尾炎、疝气、甲状腺等普外疾病诊治。', 1, 1),
(6, 4, '骨科',   'WK-GK', '门诊楼 3 层 306-310', '骨折、关节疼痛、腰椎间盘突出等诊治。', 2, 1),
(7, 0, '儿科',   'EK',    '门诊楼 1 层', '0-14 岁儿童常见病、多发病诊治。', 3, 1),
(8, 0, '皮肤科', 'PFK',   '门诊楼 4 层', '湿疹、皮炎、痤疮等皮肤疾病诊治。', 4, 1);

-- 3) 医生表：6 条（user_id 对应上面的医生账号，dept_id 归属科室）
INSERT INTO t_doctor (id, user_id, dept_id, name, title, specialty, intro, reg_fee, status) VALUES
(1, 2, 2, '赵一', '主任医师',   '慢性咳嗽、支气管哮喘、慢阻肺', '从事呼吸内科临床工作 25 年，擅长呼吸系统疑难病诊治。', 30.00, 1),
(2, 3, 3, '钱二', '副主任医师', '胃炎、胃溃疡、幽门螺杆菌根除', '消化内镜操作熟练，年完成胃镜检查 800 余例。', 20.00, 1),
(3, 4, 6, '孙三', '主治医师',   '四肢骨折、运动损伤康复', '骨科门诊常见创伤处理与术后康复指导。', 15.00, 1),
(4, 5, 7, '李四', '副主任医师', '小儿呼吸道感染、小儿腹泻', '儿科门诊 12 年，善于与患儿沟通。', 20.00, 1),
(5, 9, 2, '周明', '副主任医师', '慢阻肺、支气管哮喘、肺部感染', '呼吸内科工作 18 年，擅长慢阻肺与哮喘规范化治疗。', 20.00, 1),
(6, 10, 5, '吴倩', '主治医师',  '胆囊结石、疝气、甲状腺结节', '普外科工作 10 年，擅长腹腔镜微创手术。', 15.00, 1);

-- 4) 就诊人表：7 条（实名档案与账号分离，一个账号可绑定多位家人）
INSERT INTO t_patient (id, user_id, name, id_card, gender, birth, phone, relation) VALUES
(1, 6, '张三',   '430101200001010066', 1, '2000-01-01', '13900000011', '本人'),
(2, 7, '李梅',   '430101200102020077', 2, '2001-02-02', '13900000012', '本人'),
(3, 7, '李小宝', '430101201801010099', 1, '2018-01-01', '13900000012', '子女'),
(4, 8, '王小虎', '430101199905050088', 1, '1999-05-05', '13900000013', '本人'),
(5, 6, '张秀兰', '430101196507071023', 2, '1965-07-07', '13900000014', '父母'),
(6, 7, '李国强', '430101196308081034', 1, '1963-08-08', '13900000015', '父母'),
(7, 8, '王丽',   '430101197209091045', 2, '1972-09-09', '13900000016', '父母');

-- 5/6) 排班与号源：为 6 位医生「今天起 7 天」各生成上午/下午两个班次、每班 15 个号
--      （84 条排班、1260 个号源；系统后台「排班管理→生成号源」按钮也能生成）
DROP PROCEDURE IF EXISTS gen_schedule;
DELIMITER $$
CREATE PROCEDURE gen_schedule()
BEGIN
    DECLARE d INT DEFAULT 0;       -- 第几天
    DECLARE doc INT DEFAULT 1;     -- 医生
    DECLARE per TINYINT DEFAULT 1; -- 时段
    DECLARE fee DECIMAL(8,2);
    DECLARE sid INT;
    DECLARE i INT;
    WHILE d < 7 DO
        SET doc = 1;
        WHILE doc <= 6 DO
            SELECT reg_fee INTO fee FROM t_doctor WHERE id = doc;
            SET per = 1;
            WHILE per <= 2 DO
                INSERT INTO t_schedule (doctor_id, dept_id, work_date, period, max_num, fee, status)
                SELECT doc, dept_id, DATE_ADD(CURDATE(), INTERVAL d DAY), per, 15, fee, 1
                FROM t_doctor WHERE id = doc;
                SET sid = LAST_INSERT_ID();
                SET i = 1;
                WHILE i <= 15 DO
                    INSERT INTO t_slot (schedule_id, doctor_id, dept_id, work_date, period, seq_no, fee, status, version)
                    SELECT sid, doc, dept_id, DATE_ADD(CURDATE(), INTERVAL d DAY), per, i, fee, 0, 0
                    FROM t_doctor WHERE id = doc;
                    SET i = i + 1;
                END WHILE;
                SET per = per + 1;
            END WHILE;
            SET doc = doc + 1;
        END WHILE;
        SET d = d + 1;
    END WHILE;
END$$
DELIMITER ;

CALL gen_schedule();
DROP PROCEDURE gen_schedule;

-- 7) 预约单表：8 条（覆盖 FINISHED / VISITED / BOOKED / CANCELLED 四种状态）
SET @s1 = (SELECT id FROM t_slot WHERE doctor_id = 1 AND work_date = CURDATE() AND period = 1 AND seq_no = 1);
SET @s2 = (SELECT id FROM t_slot WHERE doctor_id = 2 AND work_date = CURDATE() AND period = 2 AND seq_no = 1);
SET @s3 = (SELECT id FROM t_slot WHERE doctor_id = 4 AND work_date = DATE_ADD(CURDATE(), INTERVAL 1 DAY) AND period = 1 AND seq_no = 1);
SET @s4 = (SELECT id FROM t_slot WHERE doctor_id = 3 AND work_date = DATE_ADD(CURDATE(), INTERVAL 1 DAY) AND period = 2 AND seq_no = 1);
SET @s5 = (SELECT id FROM t_slot WHERE doctor_id = 5 AND work_date = CURDATE() AND period = 1 AND seq_no = 1);
SET @s6 = (SELECT id FROM t_slot WHERE doctor_id = 5 AND work_date = DATE_ADD(CURDATE(), INTERVAL 1 DAY) AND period = 1 AND seq_no = 1);
SET @s7 = (SELECT id FROM t_slot WHERE doctor_id = 1 AND work_date = CURDATE() AND period = 1 AND seq_no = 2);
SET @s8 = (SELECT id FROM t_slot WHERE doctor_id = 2 AND work_date = DATE_ADD(CURDATE(), INTERVAL 2 DAY) AND period = 1 AND seq_no = 1);

INSERT INTO t_appointment (order_no, user_id, patient_id, doctor_id, dept_id, slot_id, work_date, period, seq_no, fee, status, create_time, visit_time, cancel_time) VALUES
('GH202612140001', 6, 1, 1, 2, @s1, CURDATE(), 1, 1, 30.00, 'FINISHED',
    TIMESTAMP(CURDATE(), '08:30:00'), TIMESTAMP(CURDATE(), '08:42:00'), NULL),
('GH202612140002', 7, 2, 2, 3, @s2, CURDATE(), 2, 1, 20.00, 'VISITED',
    TIMESTAMP(CURDATE(), '09:05:00'), TIMESTAMP(CURDATE(), '14:10:00'), NULL),
('GH202612140003', 7, 3, 4, 7, @s3, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 1, 1, 20.00, 'BOOKED',
    TIMESTAMP(CURDATE(), '10:10:00'), NULL, NULL),
('GH202612140004', 8, 4, 3, 6, @s4, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 2, 1, 15.00, 'BOOKED',
    TIMESTAMP(CURDATE(), '10:12:00'), NULL, NULL),
('GH202612140005', 6, 5, 5, 2, @s5, CURDATE(), 1, 1, 20.00, 'CANCELLED',
    TIMESTAMP(CURDATE(), '07:50:00'), NULL, TIMESTAMP(CURDATE(), '08:05:00')),
('GH202612140006', 7, 6, 5, 2, @s6, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 1, 1, 20.00, 'FINISHED',
    TIMESTAMP(CURDATE(), '08:40:00'), TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:00:00'), NULL),
('GH202612140007', 6, 5, 1, 2, @s7, CURDATE(), 1, 2, 30.00, 'VISITED',
    TIMESTAMP(CURDATE(), '08:50:00'), TIMESTAMP(CURDATE(), '09:10:00'), NULL),
('GH202612140008', 7, 3, 2, 3, @s8, DATE_ADD(CURDATE(), INTERVAL 2 DAY), 1, 1, 20.00, 'FINISHED',
    TIMESTAMP(CURDATE(), '09:30:00'), TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 2 DAY), '09:00:00'), NULL);

-- 占用号源：BOOKED→1，VISITED/FINISHED→2，CANCELLED 号源退回可用（status=0）
UPDATE t_slot SET status = 2, version = version + 1 WHERE id IN (@s1, @s2, @s6, @s7, @s8);
UPDATE t_slot SET status = 1, version = version + 1 WHERE id IN (@s3, @s4);
UPDATE t_slot SET version = version + 1 WHERE id = @s5;

-- 8) 接诊记录表：5 条（对应 5 个已接诊/完成的预约单）
INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice, create_time)
SELECT id, patient_id, doctor_id, '咳嗽伴咳痰 3 天', '急性支气管炎', '多饮水，口服抗生素 3 天，不适随诊',
       TIMESTAMP(CURDATE(), '08:50:00') FROM t_appointment WHERE order_no = 'GH202612140001';

INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice, create_time)
SELECT id, patient_id, doctor_id, '上腹隐痛 1 周', '慢性胃炎', '规律饮食，抑酸治疗 2 周后复查',
       TIMESTAMP(CURDATE(), '14:20:00') FROM t_appointment WHERE order_no = 'GH202612140002';

INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice, create_time)
SELECT id, patient_id, doctor_id, '反复气喘 2 年，加重 3 天', '支气管哮喘急性发作', '吸入激素，避免接触过敏原，1 周后复诊',
       TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:10:00') FROM t_appointment WHERE order_no = 'GH202612140006';

INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice, create_time)
SELECT id, patient_id, doctor_id, '咽干、咳嗽 5 天', '上呼吸道感染', '多饮水，对症治疗，症状加重及时就诊',
       TIMESTAMP(CURDATE(), '09:20:00') FROM t_appointment WHERE order_no = 'GH202612140007';

INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice, create_time)
SELECT id, patient_id, doctor_id, '反酸、烧心 2 周', '胃食管反流病', '睡前 3 小时禁食，质子泵抑制剂治疗 4 周',
       TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 2 DAY), '09:10:00') FROM t_appointment WHERE order_no = 'GH202612140008';

-- 9) 处方主表：5 条（每份病历一张处方；已缴费 3 张、待缴费 2 张）
INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, total_amount, status, create_time)
SELECT r.id, a.id, a.patient_id, a.doctor_id, 33.80, 1, TIMESTAMP(CURDATE(), '08:55:00')
FROM t_medical_record r JOIN t_appointment a ON a.id = r.appointment_id
WHERE a.order_no = 'GH202612140001';

INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, total_amount, status, create_time)
SELECT r.id, a.id, a.patient_id, a.doctor_id, 48.50, 0, TIMESTAMP(CURDATE(), '14:22:00')
FROM t_medical_record r JOIN t_appointment a ON a.id = r.appointment_id
WHERE a.order_no = 'GH202612140002';

INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, total_amount, status, create_time)
SELECT r.id, a.id, a.patient_id, a.doctor_id, 111.00, 1, TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:15:00')
FROM t_medical_record r JOIN t_appointment a ON a.id = r.appointment_id
WHERE a.order_no = 'GH202612140006';

INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, total_amount, status, create_time)
SELECT r.id, a.id, a.patient_id, a.doctor_id, 6.50, 0, TIMESTAMP(CURDATE(), '09:22:00')
FROM t_medical_record r JOIN t_appointment a ON a.id = r.appointment_id
WHERE a.order_no = 'GH202612140007';

INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, total_amount, status, create_time)
SELECT r.id, a.id, a.patient_id, a.doctor_id, 63.80, 1, TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 2 DAY), '09:15:00')
FROM t_medical_record r JOIN t_appointment a ON a.id = r.appointment_id
WHERE a.order_no = 'GH202612140008';

-- 10) 处方明细表：9 条（一行一种药品）
INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '阿莫西林胶囊', '0.25g*24粒', 2, 12.50, 25.00, '口服，每次 0.5g，每日 3 次'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140001';
INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '氨溴索片', '30mg*20片', 1, 8.80, 8.80, '口服，每次 30mg，每日 3 次'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140001';

INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '奥美拉唑肠溶胶囊', '20mg*14粒', 2, 15.00, 30.00, '口服，每次 20mg，每日 1 次，早餐前服'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140002';
INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '铝碳酸镁咀嚼片', '0.5g*20片', 1, 18.50, 18.50, '口服，每次 1g，每日 3 次，餐后 1 小时嚼服'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140002';

INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '布地奈德吸入气雾剂', '200揿/支', 1, 86.00, 86.00, '吸入，每次 2 揿，每日 2 次'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140006';
INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '沙丁胺醇气雾剂', '100μg*200揿', 1, 25.00, 25.00, '吸入，每次 1-2 揿，喘息发作时使用'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140006';

INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '复方甘草片', '100片/瓶', 1, 6.50, 6.50, '口服，每次 3 片，每日 3 次'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140007';

INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '雷贝拉唑钠肠溶片', '10mg*14片', 2, 22.00, 44.00, '口服，每次 10mg，每日 1 次，早餐前服'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140008';
INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc)
SELECT p.id, '莫沙必利片', '5mg*24片', 1, 19.80, 19.80, '口服，每次 5mg，每日 3 次，餐前服'
FROM t_prescription p JOIN t_appointment a ON a.id = p.appointment_id WHERE a.order_no = 'GH202612140008';

-- 11) 收费单表：13 条（8 张挂号费 + 5 张处方费；已缴 / 未缴 / 已退各状态齐全）
INSERT INTO t_bill (bill_no, appointment_id, patient_id, type, amount, pay_status, pay_way, pay_time, invoice_no, create_time) VALUES
('SF202612140001',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140001'), 1, 'REG', 30.00, 1, 'CASH',   TIMESTAMP(CURDATE(), '08:35:00'), 'FP202612140001',  TIMESTAMP(CURDATE(), '08:30:00')),
('SF202612140002',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140002'), 2, 'REG', 20.00, 1, 'WECHAT', TIMESTAMP(CURDATE(), '09:06:00'), 'FP202612140002',  TIMESTAMP(CURDATE(), '09:05:00')),
('SF202612140003',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140003'), 3, 'REG', 20.00, 0, NULL,     NULL,                         NULL,               TIMESTAMP(CURDATE(), '10:10:00')),
('SF202612140004',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140004'), 4, 'REG', 15.00, 1, 'ALIPAY', TIMESTAMP(CURDATE(), '10:13:00'), 'FP202612140004',  TIMESTAMP(CURDATE(), '10:12:00')),
('SF202612140005',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140005'), 5, 'REG', 20.00, 2, 'WECHAT', TIMESTAMP(CURDATE(), '07:55:00'), 'FP202612140005',  TIMESTAMP(CURDATE(), '07:50:00')),
('SF202612140006',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140006'), 6, 'REG', 20.00, 1, 'ALIPAY', TIMESTAMP(CURDATE(), '08:41:00'), 'FP202612140006',  TIMESTAMP(CURDATE(), '08:40:00')),
('SF202612140007',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140007'), 5, 'REG', 30.00, 1, 'CASH',   TIMESTAMP(CURDATE(), '08:52:00'), 'FP202612140007',  TIMESTAMP(CURDATE(), '08:50:00')),
('SF202612140008',  (SELECT id FROM t_appointment WHERE order_no = 'GH202612140008'), 3, 'REG', 20.00, 1, 'WECHAT', TIMESTAMP(CURDATE(), '09:31:00'), 'FP202612140008',  TIMESTAMP(CURDATE(), '09:30:00')),
('SF202612140001P', (SELECT id FROM t_appointment WHERE order_no = 'GH202612140001'), 1, 'PRESCRIPTION', 33.80, 1, 'ALIPAY', TIMESTAMP(CURDATE(), '08:58:00'), 'FP202612140001P', TIMESTAMP(CURDATE(), '08:55:00')),
('SF202612140002P', (SELECT id FROM t_appointment WHERE order_no = 'GH202612140002'), 2, 'PRESCRIPTION', 48.50, 0, NULL, NULL, NULL, TIMESTAMP(CURDATE(), '14:22:00')),
('SF202612140006P', (SELECT id FROM t_appointment WHERE order_no = 'GH202612140006'), 6, 'PRESCRIPTION', 111.00, 1, 'WECHAT', TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:16:00'), 'FP202612140006P', TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '09:15:00')),
('SF202612140007P', (SELECT id FROM t_appointment WHERE order_no = 'GH202612140007'), 5, 'PRESCRIPTION', 6.50, 0, NULL, NULL, NULL, TIMESTAMP(CURDATE(), '09:22:00')),
('SF202612140008P', (SELECT id FROM t_appointment WHERE order_no = 'GH202612140008'), 3, 'PRESCRIPTION', 63.80, 1, 'ALIPAY', TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 2 DAY), '09:17:00'), 'FP202612140008P', TIMESTAMP(DATE_ADD(CURDATE(), INTERVAL 2 DAY), '09:15:00'));

-- 12) 登录日志表：7 条（成功 / 失败都留痕）
INSERT INTO t_login_log (user_id, username, ip, result, login_time) VALUES
(1, 'admin',    '127.0.0.1', 'SUCCESS', TIMESTAMP(CURDATE(), '08:00:00')),
(7, 'patient2', '127.0.0.1', 'SUCCESS', TIMESTAMP(CURDATE(), '08:12:00')),
(6, 'patient1', '127.0.0.1', 'FAIL',    TIMESTAMP(CURDATE(), '08:15:00')),
(6, 'patient1', '127.0.0.1', 'SUCCESS', TIMESTAMP(CURDATE(), '08:16:00')),
(2, 'zhaoyi',   '127.0.0.1', 'SUCCESS', TIMESTAMP(CURDATE(), '08:25:00')),
(5, 'liwu',     '127.0.0.1', 'SUCCESS', TIMESTAMP(CURDATE(), '08:40:00')),
(9, 'doctor5',  '127.0.0.1', 'SUCCESS', TIMESTAMP(CURDATE(), '09:00:00'));

-- 建库结果核对：每张表行数（要求每表 ≥ 5 条）
SELECT 't_user' AS 表名, COUNT(*) AS 行数 FROM t_user
UNION ALL SELECT 't_department',        COUNT(*) FROM t_department
UNION ALL SELECT 't_doctor',            COUNT(*) FROM t_doctor
UNION ALL SELECT 't_schedule',          COUNT(*) FROM t_schedule
UNION ALL SELECT 't_slot',              COUNT(*) FROM t_slot
UNION ALL SELECT 't_patient',           COUNT(*) FROM t_patient
UNION ALL SELECT 't_appointment',       COUNT(*) FROM t_appointment
UNION ALL SELECT 't_medical_record',    COUNT(*) FROM t_medical_record
UNION ALL SELECT 't_prescription',      COUNT(*) FROM t_prescription
UNION ALL SELECT 't_prescription_item', COUNT(*) FROM t_prescription_item
UNION ALL SELECT 't_bill',              COUNT(*) FROM t_bill
UNION ALL SELECT 't_login_log',         COUNT(*) FROM t_login_log;
