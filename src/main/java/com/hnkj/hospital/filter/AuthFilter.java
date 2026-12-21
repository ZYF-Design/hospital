package com.hnkj.hospital.filter;

import com.hnkj.hospital.entity.User;
import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.FilterConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

/**
 * 权限过滤器（基础能力 1：Filter 拦截越权访问）。
 * <p>
 * 三道判断：
 * 1) 白名单直接放行（登录、注册、验证码、静态资源）；
 * 2) 没登录 → 跳登录页，并记下原地址，登录后跳回去；
 * 3) 已登录但角色与 URL 前缀不匹配 → 403。
 * <p>
 * 为什么在 Filter 里做而不是每个 Servlet 里判断：
 * 一个漏写就是越权漏洞；集中在入口拦截，新增页面默认就是受保护的。
 */
public class AuthFilter implements Filter {

    /** 不需要登录即可访问的路径前缀 */
    private static final Set<String> WHITE_LIST = new HashSet<>(Arrays.asList(
            "/auth/login", "/auth/captcha", "/auth/register", "/auth/doLogin", "/auth/doRegister",
            "/static/", "/uploads/", "/index.jsp", "/favicon.ico",
            // 患者端「只读浏览」页面：不拦登录，挂号（confirm / book）时才要求登录。
            // 这是真实医院挂号系统的做法 —— 先让人看得到科室和号源，再引导注册。
            "/patient/depts", "/patient/doctors", "/patient/schedule"));

    @Override
    public void init(FilterConfig filterConfig) {
        // 无需初始化参数
    }

    @Override
    public void doFilter(ServletRequest req, ServletResponse resp, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest request = (HttpServletRequest) req;
        HttpServletResponse response = (HttpServletResponse) resp;

        String path = request.getRequestURI().substring(request.getContextPath().length());
        if (path.isEmpty()) {
            path = "/";
        }
        if (isWhite(path)) {
            chain.doFilter(req, resp);
            return;
        }

        HttpSession session = request.getSession(false);
        User user = session == null ? null : (User) session.getAttribute("loginUser");
        if (user == null) {
            // 记住来源，登录后跳回（只记站内相对路径，防开放重定向）
            String target = request.getQueryString() == null ? path : path + "?" + request.getQueryString();
            if (path.endsWith(".json")) {
                response.setContentType("application/json;charset=UTF-8");
                response.getWriter().write("{\"code\":401,\"msg\":\"登录已超时，请重新登录\"}");
                return;
            }
            response.sendRedirect(request.getContextPath() + "/auth/login?redirect="
                    + java.net.URLEncoder.encode(target, java.nio.charset.StandardCharsets.UTF_8));
            return;
        }

        if (!hasPermission(user, path)) {
            response.setStatus(HttpServletResponse.SC_FORBIDDEN);
            request.setAttribute("message", "当前账号（" + user.getRoleText() + "）无权访问该页面");
            request.getRequestDispatcher("/WEB-INF/views/error/403.jsp").forward(request, response);
            return;
        }

        chain.doFilter(req, resp);
    }

    private boolean isWhite(String path) {
        // 根路径交给 index.jsp 分流（它自己会判断登录状态）
        if ("/".equals(path) || path.isEmpty()) {
            return true;
        }
        for (String prefix : WHITE_LIST) {
            if (path.startsWith(prefix) || path.equals(prefix)) {
                return true;
            }
        }
        return false;
    }

    /** URL 前缀与角色一一对应，管理员可访问挂号员的全部功能 */
    private boolean hasPermission(User user, String path) {
        if (user.isAdmin()) {
            return true;
        }
        if (path.startsWith("/admin/")) {
            return false;
        }
        if (path.startsWith("/doctor/")) {
            return user.isDoctor();
        }
        if (path.startsWith("/patient/")) {
            return user.isPatient();
        }
        return true;
    }

    @Override
    public void destroy() {
        // 无资源需要释放
    }
}
