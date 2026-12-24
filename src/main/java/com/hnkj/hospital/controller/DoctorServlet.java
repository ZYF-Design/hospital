package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.Appointment;
import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.entity.MedicalRecord;
import com.hnkj.hospital.entity.Prescription;
import com.hnkj.hospital.entity.User;
import com.hnkj.hospital.service.BaseDataService;
import com.hnkj.hospital.service.ClinicService;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.time.LocalDate;
import java.util.List;

/**
 * 医生端控制器：候诊工作台、接诊、写病历开处方。
 * 对应 URL：/doctor/workbench、/doctor/visit、/doctor/saveRecord、/doctor/finish
 */
@WebServlet("/doctor/*")
public class DoctorServlet extends BaseServlet {

    private final BaseDataService baseDataService = new BaseDataService();
    private final ClinicService clinicService = new ClinicService();

    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        workbench(req, resp);
    }

    public void workbench(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Doctor doctor = currentDoctor(req);
        String date = ParamUtil.str(req, "date", LocalDate.now().toString());
        String status = ParamUtil.str(req, "status", "");
        List<Appointment> list = clinicService.listByDate(doctor.getId(), date, status);

        req.setAttribute("doctor", doctor);
        req.setAttribute("date", date);
        req.setAttribute("status", status);
        req.setAttribute("appointments", list);
        req.setAttribute("waitingCount", clinicService.listByDate(doctor.getId(), date, "BOOKED").size());
        forward(req, resp, "doctor/workbench");
    }

    /** 点「接诊」：推进状态并打开病历页 */
    public void visit(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Doctor doctor = currentDoctor(req);
        int appointmentId = ParamUtil.intVal(req, "appointmentId", 0);
        MedicalRecord record = clinicService.visit(doctor.getId(), appointmentId);
        Appointment appointment = new com.hnkj.hospital.service.RegisterService().findById(appointmentId);
        Prescription prescription = clinicService.findPrescription(appointmentId);

        req.setAttribute("record", record);
        req.setAttribute("appointment", appointment);
        req.setAttribute("prescription", prescription);
        forward(req, resp, "doctor/visit");
    }

    /** 只看不改状态：从工作台点「查看」进入 */
    public void record(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Doctor doctor = currentDoctor(req);
        int appointmentId = ParamUtil.intVal(req, "appointmentId", 0);
        MedicalRecord record = clinicService.loadRecord(doctor.getId(), appointmentId);
        Appointment appointment = new com.hnkj.hospital.service.RegisterService().findById(appointmentId);
        Prescription prescription = clinicService.findPrescription(appointmentId);

        req.setAttribute("record", record);
        req.setAttribute("appointment", appointment);
        req.setAttribute("prescription", prescription);
        forward(req, resp, "doctor/visit");
    }

    /** 保存病历与处方（主从表 + 账单，同一事务） */
    public void saveRecord(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Doctor doctor = currentDoctor(req);
        int appointmentId = ParamUtil.intVal(req, "appointmentId", 0);
        java.math.BigDecimal total = clinicService.saveRecord(
                doctor.getId(),
                appointmentId,
                ParamUtil.str(req, "chief", ""),
                ParamUtil.str(req, "diagnosis", ""),
                ParamUtil.str(req, "advice", ""),
                req.getParameterValues("drugName"),
                req.getParameterValues("spec"),
                req.getParameterValues("quantity"),
                req.getParameterValues("unitPrice"),
                req.getParameterValues("usageDesc"));
        flash(req, "病历已保存，处方金额 " + total + " 元");
        redirect(req, resp, "/doctor/record?appointmentId=" + appointmentId);
    }

    /** 结束就诊：VISITED → FINISHED */
    public void finish(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Doctor doctor = currentDoctor(req);
        int appointmentId = ParamUtil.intVal(req, "appointmentId", 0);
        clinicService.finish(doctor.getId(), appointmentId);
        flash(req, "就诊已完成");
        redirect(req, resp, "/doctor/workbench");
    }

    /** 当前登录账号对应的医生档案 */
    private Doctor currentDoctor(HttpServletRequest req) {
        User user = currentUser(req);
        Doctor doctor = baseDataService.findDoctorByUser(user.getId());
        if (doctor == null) {
            throw new BizException("当前账号未关联医生档案，请联系管理员");
        }
        return doctor;
    }
}
