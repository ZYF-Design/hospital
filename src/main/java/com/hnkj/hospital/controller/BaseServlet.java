package com.hnkj.hospital.controller;

import com.hnkj.hospital.entity.User;
import com.hnkj.hospital.util.BizException;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.io.PrintWriter;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;

/**
 * 控制器基类：用「一个模块一个 Servlet + 方法名分发」代替十几个小 Servlet。
 * <p>
 * 分发规则：URL 最后一段（pathInfo）或 action 参数 → 同名方法。
 * 例如 /patient/book → 调用 book(request, response)。
 * 方法必须是 public 且形参为 (HttpServletRequest, HttpServletResponse)。
 * <p>
 * 这样做的两个好处：
 * 1) 职责清楚：一个 Servlet 管一个业务模块，不像「一个 action 一个 Servlet」那样类爆炸；
 * 2) 异常统一处理：业务异常（号已被抢、状态不允许）转成友好提示页，
 *    系统异常才抛给容器走 500 页面，答辩时能说清「什么该提示、什么该记日志」。
 */
public abstract class BaseServlet extends HttpServlet {

    @Override
    protected void service(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String action = req.getParameter("action");
        if (action == null || action.isEmpty()) {
            String pathInfo = req.getPathInfo();
            action = (pathInfo == null || pathInfo.length() <= 1) ? "index" : pathInfo.substring(1);
            int slash = action.indexOf('/');
            if (slash > 0) {
                action = action.substring(0, slash);
            }
        }

        try {
            Method m = getClass().getMethod(action, HttpServletRequest.class, HttpServletResponse.class);
            m.invoke(this, req, resp);
        } catch (NoSuchMethodException e) {
            resp.sendError(HttpServletResponse.SC_NOT_FOUND, "页面不存在：" + action);
        } catch (InvocationTargetException e) {
            Throwable cause = e.getCause();
            if (cause instanceof BizException) {
                renderBizError(req, resp, cause.getMessage());
            } else if (cause instanceof IOException) {
                throw (IOException) cause;
            } else if (cause instanceof ServletException) {
                throw (ServletException) cause;
            } else {
                throw new ServletException(cause == null ? e : cause);
            }
        } catch (IllegalAccessException e) {
            throw new ServletException("方法不可访问：" + action, e);
        }
    }

    /** 业务异常统一展示：不打印堆栈，给出可操作提示和返回按钮 */
    private void renderBizError(HttpServletRequest req, HttpServletResponse resp, String message)
            throws ServletException, IOException {
        req.setAttribute("errorMsg", message);
        req.getRequestDispatcher("/WEB-INF/views/error/biz.jsp").forward(req, resp);
    }

    /* ---------------- 子类通用工具 ---------------- */

    protected void forward(HttpServletRequest req, HttpServletResponse resp, String view)
            throws ServletException, IOException {
        req.getRequestDispatcher("/WEB-INF/views/" + view + ".jsp").forward(req, resp);
    }

    protected void redirect(HttpServletRequest req, HttpServletResponse resp, String path) throws IOException {
        resp.sendRedirect(req.getContextPath() + path);
    }

    protected void json(HttpServletResponse resp, String body) throws IOException {
        resp.setContentType("application/json;charset=UTF-8");
        try (PrintWriter out = resp.getWriter()) {
            out.write(body);
        }
    }

    protected void jsonOk(HttpServletResponse resp, String msg) throws IOException {
        json(resp, "{\"code\":200,\"msg\":" + com.hnkj.hospital.util.JsonUtil.quote(msg) + "}");
    }

    protected User currentUser(HttpServletRequest req) {
        HttpSession session = req.getSession(false);
        return session == null ? null : (User) session.getAttribute("loginUser");
    }

    /** 一次性提示：存 Session，页面展示后由 JSP 的 c:remove 清掉 */
    protected void flash(HttpServletRequest req, String message) {
        req.getSession().setAttribute("flashMsg", message);
    }

    protected void flashError(HttpServletRequest req, String message) {
        req.getSession().setAttribute("flashError", message);
    }
}
