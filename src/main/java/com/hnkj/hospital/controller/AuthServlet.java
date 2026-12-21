package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.User;
import com.hnkj.hospital.service.UserService;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.CaptchaUtil;
import com.hnkj.hospital.util.ParamUtil;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.io.OutputStream;

/**
 * 认证模块：登录、注册、注销、验证码。
 * 对应 URL：/auth/login、/auth/doLogin、/auth/register、/auth/doRegister、/auth/logout、/auth/captcha
 */
@WebServlet("/auth/*")
public class AuthServlet extends BaseServlet {

    private final UserService userService = new UserService();

    /** 默认进登录页 */
    public void index(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        login(req, resp);
    }

    public void login(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        forward(req, resp, "auth/login");
    }

    public void register(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        forward(req, resp, "auth/register");
    }

    /** 处理登录表单 */
    public void doLogin(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String username = ParamUtil.str(req, "username", "");
        String password = ParamUtil.str(req, "password", "");
        String captcha = ParamUtil.str(req, "captcha", "");
        String redirect = ParamUtil.str(req, "redirect", "");

        HttpSession session = req.getSession();
        String expect = (String) session.getAttribute(CaptchaUtil.SESSION_KEY);
        // 验证码一次性使用：比对完立刻移除，防重放
        session.removeAttribute(CaptchaUtil.SESSION_KEY);
        if (expect == null || !expect.equalsIgnoreCase(captcha)) {
            req.setAttribute("error", "验证码不正确");
            req.setAttribute("username", username);
            forward(req, resp, "auth/login");
            return;
        }

        try {
            User user = userService.login(username, password, clientIp(req));
            // 防会话固定攻击：登录成功后换一个 SessionId
            req.changeSessionId();
            session.setAttribute("loginUser", user);

            if (redirect != null && !redirect.isEmpty() && redirect.startsWith("/")) {
                redirect(req, resp, redirect);
                return;
            }
            if (user.isDoctor()) {
                redirect(req, resp, "/doctor/workbench");
            } else if (user.isAdmin()) {
                redirect(req, resp, "/admin/stat/index");
            } else {
                redirect(req, resp, "/patient/depts");
            }
        } catch (BizException e) {
            req.setAttribute("error", e.getMessage());
            req.setAttribute("username", username);
            forward(req, resp, "auth/login");
        }
    }

    /** 处理注册表单 */
    public void doRegister(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String username = ParamUtil.str(req, "username", "");
        String redirectTarget = ParamUtil.str(req, "redirect", "");
        try {
            User u = userService.register(
                    username,
                    ParamUtil.str(req, "password", ""),
                    ParamUtil.str(req, "confirmPassword", ""),
                    ParamUtil.str(req, "realName", ""),
                    ParamUtil.str(req, "phone", ""),
                    ParamUtil.str(req, "idCard", ""),
                    ParamUtil.intVal(req, "gender", 0));

            // 从挂号页被拦过来的患者：注册成功直接帮他登录，并跳回刚才要去的页面，
            // 少一步「注册→再登录」，体验更接近真实医院公众号的流程
            if (redirectTarget != null && redirectTarget.startsWith("/")) {
                req.changeSessionId();
                req.getSession().setAttribute("loginUser", u);
                flash(req, "注册成功，已自动登录，可以继续挂号了");
                redirect(req, resp, redirectTarget);
                return;
            }

            flash(req, "注册成功，请使用账号 " + u.getUsername() + " 登录");
            redirect(req, resp, "/auth/login");
        } catch (BizException e) {
            req.setAttribute("error", e.getMessage());
            req.setAttribute("form", req.getParameterMap());
            forward(req, resp, "auth/register");
        }
    }

    public void logout(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        HttpSession session = req.getSession(false);
        if (session != null) {
            // 触发 attributeRemoved → 在线人数 -1
            session.removeAttribute("loginUser");
            session.invalidate();
        }
        redirect(req, resp, "/auth/login");
    }

    /** 输出验证码图片 */
    public void captcha(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String code = CaptchaUtil.randomCode(4);
        req.getSession().setAttribute(CaptchaUtil.SESSION_KEY, code);
        resp.setContentType("image/png");
        resp.setHeader("Cache-Control", "no-store, no-cache, must-revalidate");
        resp.setHeader("Pragma", "no-cache");
        resp.setDateHeader("Expires", 0);
        try (OutputStream out = resp.getOutputStream()) {
            CaptchaUtil.writePng(CaptchaUtil.drawImage(code), out);
        }
    }

    /** 取真实客户端 IP（考虑反向代理） */
    private String clientIp(HttpServletRequest req) {
        String ip = req.getHeader("X-Forwarded-For");
        if (ip != null && !ip.isEmpty() && !"unknown".equalsIgnoreCase(ip)) {
            return ip.split(",")[0].trim();
        }
        return req.getRemoteAddr();
    }
}
