package com.hnkj.hospital.controller;

import com.hnkj.hospital.service.StatService;
import com.hnkj.hospital.util.CsvUtil;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.time.LocalDate;

/**
 * 后台·统计看板（模块⑥）：ECharts 图表 + CSV 导出（基础能力 6）。
 * 对应 URL：/admin/stat/index、/admin/stat/data、/admin/stat/export
 */
@WebServlet("/admin/stat/*")
public class StatServlet extends BaseServlet {

    private final StatService statService = new StatService();

    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        req.setAttribute("cards", statService.cards());
        req.setAttribute("trendJson", statService.trendJson(7));
        req.setAttribute("deptJson", statService.deptJson(30));
        req.setAttribute("doctorJson", statService.doctorJson(6));
        req.setAttribute("serverTime", java.time.LocalDateTime.now().withNano(0).toString().replace('T', ' '));
        forward(req, resp, "admin/stat");
    }

    /** 图数据接口：页面切换「近 7 天 / 近 30 天」时异步取 */
    public void data(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String type = ParamUtil.str(req, "type", "trend");
        int days = ParamUtil.intVal(req, "days", 7);
        String body;
        if ("dept".equals(type)) {
            body = statService.deptJson(days);
        } else if ("doctor".equals(type)) {
            body = statService.doctorJson(days);
        } else {
            body = statService.trendJson(days);
        }
        json(resp, body);
    }

    /** 导出挂号明细 CSV */
    public void export(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String from = ParamUtil.str(req, "from", LocalDate.now().minusDays(6).toString());
        String to = ParamUtil.str(req, "to", LocalDate.now().toString());
        String csv = statService.exportAppointments(from, to);
        CsvUtil.writeResponse(resp, "挂号明细_" + from + "_" + to + ".csv", csv);
    }
}
