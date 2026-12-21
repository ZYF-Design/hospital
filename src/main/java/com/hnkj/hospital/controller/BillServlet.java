package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.service.BillService;
import com.hnkj.hospital.util.Page;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

/**
 * 后台·收费管理（模块⑤）：只读查看与统计。
 * 缴费由患者在「我的缴费」里自助选支付方式完成，这里不再提供「收费」按钮。
 * 对应 URL：/admin/bill/list、/admin/bill/pay
 */
@WebServlet("/admin/bill/*")
public class BillServlet extends BaseServlet {

    private final BillService billService = new BillService();

    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        list(req, resp);
    }

    public void list(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Integer payStatus = ParamUtil.intObj(req, "payStatus");
        String type = ParamUtil.str(req, "type", "");
        String keyword = ParamUtil.str(req, "keyword", "");
        int pageNo = ParamUtil.intVal(req, "pageNo", 1);
        Page<Bill> page = billService.page(payStatus, type, keyword, pageNo, 10);

        req.setAttribute("pageResult", page);
        req.setAttribute("payStatus", payStatus);
        req.setAttribute("type", type);
        req.setAttribute("keyword", keyword);
        req.setAttribute("todayIncome", billService.todayIncome());
        forward(req, resp, "admin/bill_list");
    }

}
