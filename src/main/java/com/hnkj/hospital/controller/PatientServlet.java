package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.Appointment;
import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.entity.Department;
import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.entity.Patient;
import com.hnkj.hospital.entity.Schedule;
import com.hnkj.hospital.entity.Slot;
import com.hnkj.hospital.entity.User;
import com.hnkj.hospital.service.BaseDataService;
import com.hnkj.hospital.service.BillService;
import com.hnkj.hospital.service.PatientService;
import com.hnkj.hospital.service.RegisterService;
import com.hnkj.hospital.service.ScheduleService;
import com.hnkj.hospital.util.Page;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

/**
 * 患者端控制器：挂号主链路 科室 → 医生 → 排班 → 确认 → 我的预约。
 * 对应 URL：/patient/depts、/patient/doctors、/patient/schedule、/patient/confirm、
 * /patient/book、/patient/appointments、/patient/cancel、/patient/patients、/patient/addPatient、
 * /patient/bills、/patient/pay、/patient/doPay
 */
@WebServlet("/patient/*")
public class PatientServlet extends BaseServlet {

    private final BaseDataService baseDataService = new BaseDataService();
    private final ScheduleService scheduleService = new ScheduleService();
    private final RegisterService registerService = new RegisterService();
    private final PatientService patientService = new PatientService();
    private final BillService billService = new BillService();

    /** 挂号首页：一级/二级科室卡片 */
    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        depts(req, resp);
    }

    public void depts(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        List<Department> tree = baseDataService.deptTree(true);
        req.setAttribute("deptTree", tree);
        forward(req, resp, "patient/depts");
    }

    /** 某科室下的医生列表 */
    public void doctors(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int deptId = ParamUtil.intVal(req, "deptId", 0);
        Department dept = null;
        List<Doctor> doctors = new ArrayList<>();
        if (deptId > 0) {
            dept = baseDataService.findDept(deptId);
            doctors = baseDataService.doctorsOfDept(deptId);
        }
        req.setAttribute("dept", dept);
        req.setAttribute("doctors", doctors);
        req.setAttribute("deptTree", baseDataService.deptTree(true));
        forward(req, resp, "patient/doctors");
    }

    /** 医生未来 7 天排班与余号 */
    public void schedule(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int doctorId = ParamUtil.intVal(req, "doctorId", 0);
        Doctor doctor = baseDataService.findDoctor(doctorId);
        List<Schedule> schedules = scheduleService.upcoming(doctorId);
        req.setAttribute("doctor", doctor);
        req.setAttribute("schedules", schedules);
        forward(req, resp, "patient/schedule");
    }

    /** 确认页：选号 + 选就诊人 */
    public void confirm(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int scheduleId = ParamUtil.intVal(req, "scheduleId", 0);
        Schedule schedule = scheduleService.findById(scheduleId);
        Doctor doctor = baseDataService.findDoctor(schedule.getDoctorId());
        List<Slot> slots = scheduleService.availableSlots(schedule.getDoctorId(),
                schedule.getWorkDate(), schedule.getPeriod());
        User user = currentUser(req);
        List<Patient> patients = patientService.listByUser(user.getId());

        req.setAttribute("schedule", schedule);
        req.setAttribute("doctor", doctor);
        req.setAttribute("slots", slots);
        req.setAttribute("patients", patients);
        forward(req, resp, "patient/confirm");
    }

    /** 提交挂号（POST） */
    public void book(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        int slotId = ParamUtil.intVal(req, "slotId", 0);
        int patientId = ParamUtil.intVal(req, "patientId", 0);
        Appointment a = registerService.book(user.getId(), patientId, slotId);
        flash(req, "挂号成功！预约单号 " + a.getOrderNo() + "，请于 "
                + a.getWorkDate() + " " + a.getPeriodText() + " 第 " + a.getSeqNo() + " 号就诊。"
                + "挂号费 ￥" + a.getFee() + " 待支付，请在下方完成缴费");
        // 挂完号直接引导到「我的缴费」，患者选好支付方式付完款，挂号才算闭环
        redirect(req, resp, "/patient/bills");
    }

    /** 我的预约 */
    public void appointments(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        int pageNo = ParamUtil.intVal(req, "pageNo", 1);
        String status = ParamUtil.str(req, "status", "");
        Page<Appointment> page = registerService.myPage(user.getId(), status, pageNo, 10);
        req.setAttribute("pageResult", page);
        req.setAttribute("status", status);
        req.setAttribute("unpaidCount", billService.countUnpaid(user.getId()));
        forward(req, resp, "patient/appointments");
    }

    /** 取消预约（POST） */
    public void cancel(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        int id = ParamUtil.intVal(req, "id", 0);
        registerService.cancel(user.getId(), id);
        flash(req, "已取消预约，号源已退回");
        redirect(req, resp, "/patient/appointments");
    }

    /** 就诊人管理 */
    public void patients(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        req.setAttribute("patients", patientService.listByUser(user.getId()));
        forward(req, resp, "patient/patients");
    }

    public void addPatient(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        Patient p = new Patient();
        p.setUserId(user.getId());
        p.setName(ParamUtil.str(req, "name", ""));
        p.setIdCard(ParamUtil.str(req, "idCard", ""));
        p.setGender(ParamUtil.intVal(req, "gender", 0));
        p.setBirth(ParamUtil.str(req, "birth", ""));
        p.setPhone(ParamUtil.str(req, "phone", ""));
        p.setRelation(ParamUtil.str(req, "relation", "家属"));
        patientService.add(p);
        flash(req, "就诊人已添加");
        redirect(req, resp, "/patient/patients");
    }

    /** 我的缴费：当前账号下全部账单（未缴排前面） */
    public void bills(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        int pageNo = ParamUtil.intVal(req, "pageNo", 1);
        Page<Bill> page = billService.pageByUser(user.getId(), pageNo, 10);
        req.setAttribute("pageResult", page);
        req.setAttribute("unpaidCount", billService.countUnpaid(user.getId()));
        forward(req, resp, "patient/bills");
    }

    /** 支付确认页：核对金额 + 选支付方式 */
    public void pay(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        int id = ParamUtil.intVal(req, "id", 0);
        Bill bill = billService.getOwned(id, user.getId());
        if (!bill.isUnpaid()) {
            flashError(req, "该单已是「" + bill.getPayStatusText() + "」状态，无需支付");
            redirect(req, resp, "/patient/bills");
            return;
        }
        req.setAttribute("bill", bill);
        forward(req, resp, "patient/pay");
    }

    /** 提交支付（POST）：支付方式由患者自己选，服务端只认白名单里的三种 */
    public void doPay(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        User user = currentUser(req);
        int id = ParamUtil.intVal(req, "id", 0);
        String payWay = ParamUtil.str(req, "payWay", "");
        Bill bill = billService.payByPatient(id, user.getId(), payWay);
        flash(req, "支付成功！已通过「" + bill.getPayWayText() + "」支付 ￥" + bill.getAmount()
                + "，发票号 " + bill.getInvoiceNo() + "，可在后台收费管理中查看");
        redirect(req, resp, "/patient/bills");
    }

    /** 供 JSP 计算价格展示（保留两位小数） */
    public static String money(BigDecimal v) {
        return v == null ? "0.00" : v.setScale(2, java.math.RoundingMode.HALF_UP).toString();
    }
}
