package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.entity.Schedule;
import com.hnkj.hospital.entity.Slot;
import com.hnkj.hospital.service.BaseDataService;
import com.hnkj.hospital.service.ScheduleService;
import com.hnkj.hospital.util.Page;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.util.List;

/**
 * 后台·排班与号源管理（模块②）。
 * 对应 URL：/admin/schedule/list、/admin/schedule/create、/admin/schedule/save、
 * /admin/schedule/generate、/admin/schedule/stop、/admin/schedule/resume、
 * /admin/schedule/delete、/admin/schedule/slots
 */
@WebServlet("/admin/schedule/*")
public class ScheduleServlet extends BaseServlet {

    private final ScheduleService scheduleService = new ScheduleService();
    private final BaseDataService baseDataService = new BaseDataService();

    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        list(req, resp);
    }

    public void list(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int doctorId = ParamUtil.intVal(req, "doctorId", 0);
        String dateFrom = ParamUtil.str(req, "dateFrom", "");
        String dateTo = ParamUtil.str(req, "dateTo", "");
        int pageNo = ParamUtil.intVal(req, "pageNo", 1);
        Page<Schedule> page = scheduleService.page(doctorId > 0 ? doctorId : null, dateFrom, dateTo, pageNo, 10);

        req.setAttribute("pageResult", page);
        req.setAttribute("doctorId", doctorId);
        req.setAttribute("dateFrom", dateFrom);
        req.setAttribute("dateTo", dateTo);
        req.setAttribute("doctors", baseDataService.doctorPage(null, null, 1, 1, 100).getList());
        forward(req, resp, "admin/schedule_list");
    }

    public void create(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        req.setAttribute("doctors", baseDataService.doctorPage(null, null, 1, 1, 100).getList());
        forward(req, resp, "admin/schedule_edit");
    }

    public void save(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        scheduleService.createSchedule(
                ParamUtil.intVal(req, "doctorId", 0),
                ParamUtil.str(req, "workDate", ""),
                ParamUtil.intVal(req, "period", 1),
                ParamUtil.intVal(req, "maxNum", 15));
        flash(req, "排班已创建，号源已同步生成");
        redirect(req, resp, "/admin/schedule/list");
    }

    /** 补生成号源（幂等：已生成过会被拒绝） */
    public void generate(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int id = ParamUtil.intVal(req, "id", 0);
        int n = scheduleService.generateSlots(id);
        flash(req, "已生成 " + n + " 个号源");
        redirect(req, resp, "/admin/schedule/list");
    }

    public void stop(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        scheduleService.stop(ParamUtil.intVal(req, "id", 0));
        flash(req, "已停诊，未预约的号源已关闭");
        redirect(req, resp, "/admin/schedule/list");
    }

    public void resume(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        scheduleService.resume(ParamUtil.intVal(req, "id", 0));
        flash(req, "已恢复出诊，号源已重新开放");
        redirect(req, resp, "/admin/schedule/list");
    }

    public void delete(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        scheduleService.delete(ParamUtil.intVal(req, "id", 0));
        flash(req, "排班已删除");
        redirect(req, resp, "/admin/schedule/list");
    }

    /** 某班次的号源明细：号序 / 状态 / 版本号，可用来演示并发扣号结果 */
    public void slots(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int id = ParamUtil.intVal(req, "id", 0);
        Schedule schedule = scheduleService.findById(id);
        req.setAttribute("schedule", schedule);
        req.setAttribute("slots", scheduleService.listSlots(id));
        forward(req, resp, "admin/slot_list");
    }
}
