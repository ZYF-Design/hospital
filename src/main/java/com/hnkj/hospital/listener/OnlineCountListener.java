package com.hnkj.hospital.listener;

import com.hnkj.hospital.entity.User;
import jakarta.servlet.ServletContext;
import jakarta.servlet.http.HttpSession;
import jakarta.servlet.http.HttpSessionAttributeListener;
import jakarta.servlet.http.HttpSessionBindingEvent;
import jakarta.servlet.http.HttpSessionEvent;
import jakarta.servlet.http.HttpSessionListener;

import java.util.concurrent.atomic.AtomicInteger;

/**
 * 在线人数监听器（基础能力 7：Listener 统计在线人数）。
 * <p>
 * 这里统计的是「已登录在线人数」，不是 Session 数：
 * 未登录用户访问登录页也会创建 Session，把它算进在线人数没有意义。
 * 所以挂在 Session 属性变化上——loginUser 被放进去 +1，被移除或 Session 销毁 -1。
 * <p>
 * AtomicInteger 而不是 int：多个请求线程会同时改这个值，int 的 ++ 不是原子操作。
 * 注册方式：统一写在 web.xml（不用 @WebListener，避免注解与 web.xml 重复注册）。
 */
public class OnlineCountListener implements HttpSessionListener, HttpSessionAttributeListener {

    private static final String ONLINE_KEY = "onlineCount";
    private static final AtomicInteger ONLINE = new AtomicInteger(0);

    @Override
    public void sessionCreated(HttpSessionEvent se) {
        refresh(se.getSession().getServletContext());
    }

    @Override
    public void sessionDestroyed(HttpSessionEvent se) {
        HttpSession session = se.getSession();
        // Session 超时或被 invalidate 时，属性移除事件不一定触发，这里兜底
        if (session.getAttribute("loginUser") != null) {
            ONLINE.decrementAndGet();
        }
        refresh(session.getServletContext());
    }

    @Override
    public void attributeAdded(HttpSessionBindingEvent event) {
        if ("loginUser".equals(event.getName())) {
            ONLINE.incrementAndGet();
            refresh(event.getSession().getServletContext());
        }
    }

    @Override
    public void attributeRemoved(HttpSessionBindingEvent event) {
        if ("loginUser".equals(event.getName())) {
            ONLINE.decrementAndGet();
            refresh(event.getSession().getServletContext());
        }
    }

    @Override
    public void attributeReplaced(HttpSessionBindingEvent event) {
        // 同一 Session 重复登录（切换账号）时值被替换，人数不变，无需处理
    }

    /** 把最新人数写进 application 作用域，任意页面 ${onlineCount} 可读 */
    private void refresh(ServletContext ctx) {
        int v = Math.max(0, ONLINE.get());
        ctx.setAttribute(ONLINE_KEY, v);
    }

    public static int current() {
        return ONLINE.get();
    }

    /** 供页面判断：某个用户是否已登录 */
    public static boolean isLogin(HttpSession session) {
        return session != null && session.getAttribute("loginUser") instanceof User;
    }
}
