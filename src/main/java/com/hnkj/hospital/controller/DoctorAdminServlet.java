package com.hnkj.hospital.controller;

import com.hnkj.hospital.dao.DoctorDao;
import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.entity.User;
import com.hnkj.hospital.service.BaseDataService;
import com.hnkj.hospital.service.UserService;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.Page;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.MultipartConfig;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.Part;

import java.io.File;
import java.math.BigDecimal;
import java.util.List;
import java.util.UUID;

/**
 * 后台·医生管理（模块①）：组合查询分页 + 增删改 + 头像上传。
 * 对应 URL：/admin/doctor/list、/admin/doctor/edit、/admin/doctor/save、/admin/doctor/delete
 * <p>
 * 文件上传（基础能力 4）用 Servlet 3.0+ 的 Part API，不引第三方 jar：
 * 1) 表单 enctype=multipart/form-data，本类加 @MultipartConfig 才能用 request.getPart；
 * 2) 校验三件事：大小、扩展名、Content-Type（只看扩展名可被改名绕过）；
 * 3) 存盘用 UUID 重命名，避免同名覆盖，也避免原始文件名带路径穿越（../）。
 */
@WebServlet("/admin/doctor/*")
@MultipartConfig(fileSizeThreshold = 1024 * 512, maxFileSize = 2 * 1024 * 1024, maxRequestSize = 4 * 1024 * 1024)
public class DoctorAdminServlet extends BaseServlet {

    private static final long MAX_SIZE = 2 * 1024 * 1024L;

    private final BaseDataService baseDataService = new BaseDataService();
    private final UserService userService = new UserService();
    private final DoctorDao doctorDao = new DoctorDao();

    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        list(req, resp);
    }

    public void list(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int deptId = ParamUtil.intVal(req, "deptId", 0);
        String keyword = ParamUtil.str(req, "keyword", "");
        int pageNo = ParamUtil.intVal(req, "pageNo", 1);
        Page<Doctor> page = baseDataService.doctorPage(deptId > 0 ? deptId : null, keyword, null, pageNo, 10);

        req.setAttribute("pageResult", page);
        req.setAttribute("deptId", deptId);
        req.setAttribute("keyword", keyword);
        req.setAttribute("deptFlat", baseDataService.deptFlat());
        forward(req, resp, "admin/doctor_list");
    }

    public void edit(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int id = ParamUtil.intVal(req, "id", 0);
        Doctor doctor = id > 0 ? baseDataService.findDoctor(id) : new Doctor();
        List<User> candidates = doctorDao.listUnboundDoctorUsers();
        if (id > 0 && doctor.getUserId() != null) {
            User bound = userService.findById(doctor.getUserId());
            if (bound != null) {
                candidates.add(0, bound);
            }
        }
        req.setAttribute("doctor", doctor);
        req.setAttribute("deptFlat", baseDataService.deptFlat());
        req.setAttribute("users", candidates);
        forward(req, resp, "admin/doctor_edit");
    }

    public void save(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        int id = ParamUtil.intVal(req, "id", 0);

        Doctor d = new Doctor();
        d.setId(id > 0 ? id : null);
        d.setDeptId(ParamUtil.intVal(req, "deptId", 0));
        d.setName(ParamUtil.str(req, "name", ""));
        d.setTitle(ParamUtil.str(req, "title", ""));
        d.setSpecialty(ParamUtil.str(req, "specialty", ""));
        d.setIntro(ParamUtil.str(req, "intro", ""));
        d.setRegFee(ParamUtil.money(req, "regFee", new BigDecimal("10.00")));
        d.setStatus(ParamUtil.intVal(req, "status", 1));

        // 账号：优先用「新建账号」填的账号密码，否则用下拉里选中的已有账号
        String newUsername = ParamUtil.str(req, "newUsername", "");
        if (newUsername != null && !newUsername.isEmpty()) {
            User u = userService.createStaff(newUsername, ParamUtil.str(req, "newPassword", "123456"), d.getName(), "DOCTOR");
            d.setUserId(u.getId());
        } else if (id == 0) {
            d.setUserId(ParamUtil.intObj(req, "userId"));
        }

        String avatar = saveAvatar(req, id);
        if (avatar != null) {
            d.setAvatar(avatar);
        } else if (id > 0) {
            d.setAvatar(baseDataService.findDoctor(id).getAvatar());
        }

        baseDataService.saveDoctor(d);
        flash(req, id > 0 ? "医生信息已更新" : "医生档案已创建");
        redirect(req, resp, "/admin/doctor/list");
    }

    public void delete(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        baseDataService.deleteDoctor(ParamUtil.intVal(req, "id", 0));
        flash(req, "医生已删除");
        redirect(req, resp, "/admin/doctor/list");
    }

    /**
     * 保存头像文件，返回可直接放进 <img src> 的相对路径；没有上传则返回 null。
     */
    private String saveAvatar(HttpServletRequest req, int doctorId) {
        Part part;
        try {
            part = req.getPart("avatarFile");
        } catch (Exception e) {
            return null; // 表单不是 multipart 或没有该字段
        }
        if (part == null || part.getSize() == 0) {
            return null;
        }
        if (part.getSize() > MAX_SIZE) {
            throw new BizException("头像不能超过 2MB");
        }
        String submitted = part.getSubmittedFileName();
        String ext = "";
        if (submitted != null && submitted.lastIndexOf('.') > 0) {
            ext = submitted.substring(submitted.lastIndexOf('.')).toLowerCase();
        }
        String contentType = part.getContentType() == null ? "" : part.getContentType().toLowerCase();
        boolean okExt = ".jpg".equals(ext) || ".jpeg".equals(ext) || ".png".equals(ext) || ".gif".equals(ext);
        if (!okExt || !contentType.startsWith("image/")) {
            throw new BizException("只允许上传 jpg / png / gif 格式的图片");
        }

        String dir = req.getServletContext().getRealPath("/uploads");
        File dirFile = new File(dir);
        if (!dirFile.exists() && !dirFile.mkdirs()) {
            throw new BizException("创建上传目录失败：" + dir);
        }
        // UUID 重命名：防同名覆盖 + 防原始文件名里的路径穿越
        String fileName = "doctor_" + (doctorId > 0 ? doctorId : "new") + "_" + UUID.randomUUID().toString().replace("-", "") + ext;
        try {
            part.write(new File(dirFile, fileName).getAbsolutePath());
        } catch (Exception e) {
            throw new BizException("头像保存失败：" + e.getMessage(), e);
        }
        return "uploads/" + fileName;
    }
}
