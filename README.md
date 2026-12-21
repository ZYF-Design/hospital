# 医院门诊预约挂号系统

> 湖南科技职业学院 · 软件学院 · 《Java Web 应用开发》课程期末实训
> 选题库 **22 号**（预约管理类，难度 ★★★，建议 3 人）

技术栈严格对齐实训要求：**JDK 17 + Servlet 6.0（jakarta 命名空间）+ Tomcat 10.1 + MySQL 8.0 + JSP/EL/JSTL 3.0 + JDBC + HikariCP + Maven**，不使用 Spring / MyBatis / 任何前端框架，JSP 只负责展示。

---

## 〇、环境版本（第 1 周环境核对）

另一组同学/老师照此表准备环境，版本一致即可直接跑：

| 组件 | 要求版本 | 本项目实测 | 验证方式 |
|---|---|---|---|
| JDK | 17 | 17.0.3.1 LTS（`E:\jdk_17`） | `java -version` |
| Tomcat | 10.1.x | 10.1.19（`E:\apache-tomcat10`） | 启动后访问 `http://localhost:8080` |
| MySQL | 8.0.x | 8.0.17 | `mysql -u root -p` 能登录 |
| Maven | 3.9.x（3.8+ 均可） | 3.8.4（`E:\apache-maven-3.8.4`） | `mvn -v` |
| IDEA | 2023 及以上 | Ultimate 2024.1 | 导入 Maven 工程并启动 Tomcat |
| Git | 2.x | 2.55.0 | `git --version` |

> 详细核对结果（含登录页 10 项验收）见 `16-医院门诊预约挂号系统-环境核对表.docx`。

### 最快跑起来（命令行，不用 IDEA）

`cd` 到本目录，按顺序执行 4 条命令（JDK 17 / Maven 3.8+ / MySQL 8.0 已就绪）：

1. **建库**：Navicat 执行 `16-医院门诊预约挂号系统-db.sql`（或 `sql/hospital_registration.sql`）；命令行也可
   `mysql -u root -p --default-character-set=utf8mb4 < 16-医院门诊预约挂号系统-db.sql`
   > ⚠ **注意**：该脚本是「全新初始化」脚本，第一句会执行 `DROP DATABASE IF EXISTS hospital_registration`，
   > 删除同名库的全部表和已有数据。若本机已有 `hospital_registration` 库，请先备份
   > （`mysqldump -u root -p hospital_registration > backup.sql`），或把脚本中的库名改成其他名字再执行。
2. **生成本地数据库配置**：把 `src\main\resources\db.properties.example` 复制为同目录 `db.properties`，修改其中
   `jdbc.username` 与 `jdbc.password` 为本机 MySQL 账号密码（`db.properties` 已被 `.gitignore` 排除，不会入库）
3. **打包**：`mvn clean package` → 得到 `target\hospital-registration.war`
4. **部署**：把 war 复制为 `E:\apache-tomcat10\webapps\hospital-registration.war`，双击 `E:\apache-tomcat10\bin\startup.bat`，
   浏览器访问 `http://localhost:8080/hospital-registration/`

> 常见报错对照：访问 404 或应用启动失败 → 看 Tomcat 控制台，若出现
> `Access denied for user 'root'@'localhost'`，是第 2 步密码没配对（连接池初始化失败会导致整个应用不启动）。

---

## 一、快速启动（IDEA 方式，5 步）

1. **建库**：用 Navicat 打开 `16-医院门诊预约挂号系统-db.sql`（或 `sql/hospital_registration.sql`），全选执行。
   脚本会建 12 张表（每表含 create_time、update_time）、24 个外键，插入每表 ≥5 条初始数据，
   并自动为「今天起 7 天」的 6 位医生生成上午/下午号源（84 条排班 / 1260 个号源）；末尾会逐表打印行数。
   > ⚠ 脚本第一句会 `DROP DATABASE IF EXISTS hospital_registration`（删库重建）：已有同名库时请先备份，或把脚本中的库名改成新库名再执行。
2. **改连接**：`src/main/resources/db.properties` 里改 `jdbc.username` / `jdbc.password` 为本机 MySQL 账号密码
   （刚克隆的工程没有此文件，先复制 `db.properties.example` 为 `db.properties` 再改；密码不入库）。
3. **导入工程**：IDEA → Open → 选本目录（pom.xml）→ 等 Maven 下载依赖（首次约 1—3 分钟）。
4. **配置 Tomcat**：Run → Edit Configurations → + → Tomcat Server → Local
   - Application server：Tomcat 10.1.x（**必须是 10.x，Tomcat 9 无法部署 jakarta 工程**）
   - Deployment → + → Artifact → `hospital-registration:war exploded`，Application context 填 `/hospital-registration`
   - 建议加 VM options：`-Dfile.encoding=UTF-8`
5. **启动**：浏览器打开 `http://localhost:8080/hospital-registration/`，用下面的演示账号登录。

### 演示账号（密码统一 `123456`）

| 角色 | 账号 | 密码 | 入口 |
|---|---|---|---|
| 患者 | `patient1` / `patient2` / `patient3` | 123456 | `/patient/depts` 预约挂号 |
| 医生 | `zhaoyi`（赵一 主任医师）/ `qianer` / `sunsan` / `liwu` | 123456 | `/doctor/workbench` 候诊与接诊 |
| 挂号员（管理员） | `admin` | 123456 | `/admin/stat/index` 后台全部功能 |

> 密码存储为 `MD5(明文 + ":" + 用户名)`，加盐规则见 `MD5Util`，库里不存明文。

---

## 二、工程结构

```
hospital-registration
├── pom.xml                          Maven 依赖（Servlet 6 / JSTL 3 / MySQL 8 / HikariCP / commons-io / JUnit 5）
├── .gitignore                       忽略 target、.idea、db.properties 等本地文件
├── 16-医院门诊预约挂号系统-db.sql   交付用建库脚本（= sql/hospital_registration.sql = db/hospital.sql）
├── sql/hospital_registration.sql    建库脚本 + 24 外键 + 每表≥5条初始数据 + 号源生成存储过程
└── src/main
    ├── java/com/hnkj/hospital
    │   ├── entity        User / Department / Doctor / Schedule / Slot / Patient
    │   │                 Appointment / MedicalRecord / Prescription(+Item) / Bill
    │   ├── dao           BaseDao + 9 个 DAO（全部 PreparedStatement 预编译）
    │   ├── service       UserService / PatientService / BaseDataService / ScheduleService
    │   │                 RegisterService（挂号主链路）/ ClinicService（接诊处方）/ BillService / StatService
    │   ├── controller    BaseServlet + 8 个 Servlet（按模块划分，方法名分发）
    │   ├── filter        EncodingFilter（编码）/ AuthFilter（登录与角色拦截）
    │   ├── listener      AppContextListener（连接池 + 定时爽约）/ OnlineCountListener（在线人数）
    │   └── util          DBUtil / Page / JsonUtil / MD5Util / CaptchaUtil / CsvUtil / ParamUtil / BizException
    ├── resources
    │   ├── db.properties.example     连接配置模板（复制为 db.properties 后填密码；后者不入库）
    │   └── db.properties             本机配置（.gitignore 已排除，不提交到仓库）
    └── webapp
        ├── index.jsp                 入口：未登录跳患者挂号首页，已登录按角色分流
        ├── static/css/app.css        全站手写样式
        └── WEB-INF
            ├── web.xml               Filter / Listener / session-timeout / error-page
            └── views                 JSP 页面（放在 WEB-INF 下防止直接访问）
                ├── auth/             login / register
                ├── patient/          depts / doctors / schedule / confirm / appointments / patients / bills / pay
                ├── doctor/           workbench / visit
                ├── admin/            dept_* / doctor_* / schedule_* / slot_list / bill_list / stat
                └── error/            403 / 404 / 500 / biz
```

分层规矩：`controller` 只做取参、调 Service、转发；`service` 管事务与业务规则；`dao` 只管 SQL；`entity` 只装数据；JSP 里**没有一行 Java 业务代码**，列表一律 `c:forEach` 渲染。

---

## 三、八项基础能力对照表（答辩自查用）

| 序号 | 能力项 | 本系统落点 | 现场怎么演示 |
|---|---|---|---|
| 1 | 用户与权限 | `t_user.role` 三角色；`AuthFilter` 按 URL 前缀拦截；登录后 `changeSessionId()` 防会话固定 | 未登录直访 `/admin/dept/list` → 跳登录；用患者账号访问 `/admin/*` → 403 |
| 2 | 查询与分页 | 医生：科室 + 姓名/擅长模糊；预约单：日期区间 + 状态 + 单号/姓名；`Page` 统一下发页码与总数 | 「医生管理」改每页条数、组合条件查询；`/patient/appointments?status=BOOKED` |
| 3 | 增删改查与校验 | 科室、医生、排班、就诊人、处方均为完整 CRUD；前端 `onsubmit` 校验 + 后端 `BizException` 兜底 | 提交空姓名 / 20 位身份证 / 负挂号费，观察提示且库中无脏数据 |
| 4 | 文件上传 | 医生头像 `Part` API，限 jpg/png/gif ≤2MB，UUID 重命名，上传后列表即时显示 | 医生编辑页上传图片 → 保存 → 列表头像立刻可见 |
| 5 | 状态流转与事务 | 预约单 `BOOKED→VISITED→FINISHED`，岔路 `CANCELLED / NO_SHOW`；挂号、取消、接诊、处方、缴费全部事务包裹 | 挂号后看 `t_appointment` + `t_slot` + `t_bill` 三表同时变化；取消后号源 `status` 回到 0 |
| 6 | 统计与导出 | ECharts 折线/饼图/柱状三图；挂号明细 CSV 导出（带 UTF-8 BOM） | 打开统计看板；点导出用 Excel 打开，中文不乱码 |
| 7 | 会话与监听器 | `web.xml` session-timeout=30；`OnlineCountListener` 统计登录在线人数；`AppContextListener` 起线程每天标记爽约 | 后台右上角「在线 N 人」随登录/退出变化；查 `t_login_log` |
| 8 | 测试与部署 | JUnit 5 共 20 条单元用例（含患者缴费的支付方式校验）（`src/test`）；集成用例见设计文档第 4 章；部署步骤即本文档 | `mvn test` 或 IDEA 里跑绿；按本文档从零部署一遍 |

---

## 四、核心实现说明（答辩会被追问的三点）

### 1. 号源为什么不超卖

三道闸，从弱到强：

```
① 应用层先查 status=0  ——  挡掉 99% 的重复点击，给出友好提示
② CAS 更新：UPDATE t_slot SET status=1, version=version+1
             WHERE id=? AND status=0 AND version=?
            影响行数=0 → 说明被别人抢先，抛「手慢了」
③ 数据库唯一索引 uk_appt_slot(slot_id)  ——  任何漏网的重复插入都会被拦
```

为什么这么做而不是 `SELECT ... FOR UPDATE`：挂号是**短事务、高冲突**场景，悲观锁会把行锁持有到事务结束，并发一高就排队；CAS 只在写的那一瞬间加行锁，失败方立刻得到反馈，代价是一次失败重试。

### 2. 事务边界在哪

`Service` 里显式 `conn.setAutoCommit(false)`，`DAO` 接收同一个 `Connection`。例如挂号要同时做四件事（占号、写预约单、生成挂号费账单、校验唯一索引），任一失败整体 `rollback`，不会出现「号占了没单子」。

### 3. 状态为什么不能直接 `UPDATE ... SET status=?`

所有状态迁移都带旧状态条件：`WHERE id=? AND status='BOOKED'`。影响行数为 0 说明状态已被别人改过（患者取消的同时医生点接诊），直接失败并提示刷新，避免「取消后又被接诊」这类脏数据。

---

## 五、常见问题

- **启动报 `ClassNotFoundException: jakarta.servlet.*`**：Tomcat 用的还是 9.x，换 10.1。
- **JSP 报 `jakarta.tags.core` 找不到**：缺 JSTL 3.0 的 impl（`org.glassfish.web:jakarta.servlet.jsp.jstl:3.0.1`），Maven 里已有，确认 `WEB-INF/lib` 里有该 jar。
- **页面中文乱码**：① Tomcat 的 `conf/server.xml` 里 Connector 加 `URIEncoding="UTF-8"`；② IDEA 的 VM options 加 `-Dfile.encoding=UTF-8`。
- **统计看板空白**：机房无外网时 ECharts CDN 加载不到，把 `echarts.min.js` 下载到 `static/js/`，把 `stat.jsp` 里的 `<script src>` 改成本地路径。
- **想看并发效果**：开两个浏览器（或一个正常窗口 + 一个无痕窗口）登录不同患者，同时对同一个号序点「确认挂号」，只有一个成功，另一个提示「手慢了」。

---

## 六、提交材料命名（对应实训方案表 8）

| 材料 | 文件名 |
|---|---|
| 源代码 | `组号-医院门诊预约挂号系统-源码.zip`（含 src / webapp / pom.xml / sql） |
| 数据库备份 | `组号-医院门诊预约挂号系统-数据库.sql` |
| 项目设计文档 | `组号-医院门诊预约挂号系统-设计文档.docx` / `.pdf` |
| 答辩 PPT | `组号-医院门诊预约挂号系统-答辩.pptx`（≤15 页） |

---

## 七、演示数据（可选，一键生成）

`tools/seed_demo.py` 可批量生成演示数据：12 位医生 / 15 个科室 / 30 位就诊人 / 460+ 预约单 / 200+ 病历与处方 / 600+ 收费单，并补齐「过去 6 天 + 今天 + 未来 6 天」的排班与号源，统计图表才有内容。

```bash
pip install pymysql
python tools/seed_demo.py           # 已有数据则自动跳过
python tools/seed_demo.py --force   # 清空演示数据后重新生成
```

新增账号（密码均为 `123456`）：`patient4`—`patient12`、`doctor5`—`doctor12`。

---

## 八、患者自助缴费（流程）

- **入口**：患者端顶部「我的缴费」；挂号成功、医生开完处方后都会跳到这里
- **流程**：点「去支付」→ 选支付方式（**支付宝 / 微信支付 / 现金（到院窗口）**）→ 确认支付
  → 账单变为「已缴」并生成发票号；处方费支付后同步把处方置为「已缴费」
- **后台**：「收费管理」改为只读，能看到患者选的支付方式、缴费时间、发票号，不再有「收费」按钮
- **提醒**：我的预约页顶部会提示「您有 N 笔费用待缴纳 → 去缴费」
- **权限**：只能支付「自己账号下就诊人」的账单，改 URL 去支付别人的账单会被拒绝
- **实现顺序**：校验支付方式白名单 → 账单属于当前账号 → `pay_status=0` 才更新（防重复支付）→
  与处方状态同一事务提交（`BillService.payByPatient`）

---

## 九、数据库外键关系（ER 图连线）

12 张表共 **24 个外键约束**（`sql/hospital_registration.sql` 已内联定义，现有库已同步执行）：

| 子表.列 | 父表.列 | 删除策略 |
|---|---|---|
| t_doctor.user_id / dept_id | t_user.id / t_department.id | RESTRICT |
| t_schedule.doctor_id / dept_id | t_doctor.id / t_department.id | RESTRICT |
| t_slot.schedule_id | t_schedule.id | **CASCADE**（号源从属排班） |
| t_slot.doctor_id / dept_id | t_doctor.id / t_department.id | RESTRICT |
| t_patient.user_id | t_user.id | RESTRICT |
| t_appointment.user_id / patient_id / doctor_id / dept_id / slot_id | t_user.id / t_patient.id / t_doctor.id / t_department.id / t_slot.id | RESTRICT |
| t_medical_record.appointment_id / patient_id / doctor_id | t_appointment.id / t_patient.id / t_doctor.id | RESTRICT |
| t_prescription.record_id / appointment_id / patient_id / doctor_id | t_medical_record.id / t_appointment.id / t_patient.id / t_doctor.id | RESTRICT |
| t_prescription_item.prescription_id | t_prescription.id | **CASCADE**（主从明细） |
| t_bill.appointment_id / patient_id | t_appointment.id / t_patient.id | RESTRICT |
| t_login_log.user_id | t_user.id | SET NULL（保留日志） |

**没有加外键的地方**：`t_department.parent_id` 根科室用 `0` 作哨兵值（0 不在 `t_department.id` 中），无法自关联外键；一级/二级科室的树形关系由应用层维护。

> 已有库如需补外键，请重新执行 `sql/hospital_registration.sql`（**会删除并重建同名库，执行前务必先备份**），再跑 `python tools/seed_demo.py` 生成演示数据。

> 字段规范：12 张表均含 `create_time`、`update_time` DATETIME 字段（`update_time` 带 `ON UPDATE CURRENT_TIMESTAMP` 自动刷新）；设计文档 3.3.3 逐表列出 12 张字段设计表，3.3.4 汇总 9 个唯一索引、13 个普通索引与 24 个外键。
