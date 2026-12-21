package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.Department;
import com.hnkj.hospital.service.BaseDataService;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import java.util.List;

/**
 * 后台·科室管理（模块①）：树形列表 + 增删改查。
 * 对应 URL：/admin/dept/list、/admin/dept/edit、/admin/dept/save、/admin/dept/delete
 */
@WebServlet("/admin/dept/*")
public class DeptServlet extends BaseServlet {

    private final BaseDataService baseDataService = new BaseDataService();

    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        list(req, resp);
    }

    public void list(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        List<Department> tree = baseDataService.deptTree(false);
        req.setAttribute("deptTree", tree);
        req.setAttribute("deptFlat", baseDataService.deptFlat());
        forward(req, resp, "admin/dept_list");
    }

    public void edit(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int id = ParamUtil.intVal(req, "id", 0);
        Department dept = id > 0 ? baseDataService.findDept(id) : new Department();
        req.setAttribute("dept", dept);
        req.setAttribute("deptFlat", baseDataService.deptFlat());
        forward(req, resp, "admin/dept_edit");
    }

    public void save(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        Department d = new Department();
        int id = ParamUtil.intVal(req, "id", 0);
        d.setId(id > 0 ? id : null);
        d.setParentId(ParamUtil.intVal(req, "parentId", 0));
        d.setName(ParamUtil.str(req, "name", ""));
        d.setCode(ParamUtil.str(req, "code", ""));
        d.setLocation(ParamUtil.str(req, "location", ""));
        d.setIntro(ParamUtil.str(req, "intro", ""));
        d.setSortNo(ParamUtil.intVal(req, "sortNo", 0));
        d.setStatus(ParamUtil.intVal(req, "status", 1));
        baseDataService.saveDept(d);
        flash(req, id > 0 ? "科室已更新" : "科室已新增");
        redirect(req, resp, "/admin/dept/list");
    }

    public void delete(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        baseDataService.deleteDept(ParamUtil.intVal(req, "id", 0));
        flash(req, "科室已删除");
        redirect(req, resp, "/admin/dept/list");
    }
}
