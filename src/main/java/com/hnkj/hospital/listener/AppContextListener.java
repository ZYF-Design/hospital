package com.hnkj.hospital.listener;

import com.hnkj.hospital.service.RegisterService;
import com.hnkj.hospital.util.DBUtil;
import jakarta.servlet.ServletContext;
import jakarta.servlet.ServletContextEvent;
import jakarta.servlet.ServletContextListener;

import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * 应用生命周期监听器：
 * 1) 容器启动时初始化 HikariCP 连接池（只初始化一次，全应用共用）；
 * 2) 启动一个守护线程，每天凌晨 00:10 把「过期未就诊」的预约标记为爽约；
 * 3) 容器关闭时停线程、关连接池。
 * <p>
 * 为什么把连接池放这里：如果用「第一次访问时才初始化」，
 * 上线后第一个用户要等建连，而且并发首次访问会重复初始化。
 */
public class AppContextListener implements ServletContextListener {

    private ScheduledExecutorService scheduler;

    @Override
    public void contextInitialized(ServletContextEvent sce) {
        ServletContext ctx = sce.getServletContext();
        DBUtil.init();
        ctx.setAttribute("APP_NAME", "医院门诊预约挂号系统");
        ctx.setAttribute("START_TIME", java.time.LocalDateTime.now().toString());

        scheduler = Executors.newSingleThreadScheduledExecutor(r -> {
            Thread t = new Thread(r, "no-show-scheduler");
            t.setDaemon(true);   // 守护线程：不阻止 Tomcat 正常关闭
            return t;
        });
        // 启动后延迟 1 分钟跑一次，之后每天一次
        scheduler.scheduleAtFixedRate(() -> {
            try {
                int n = new RegisterService().markNoShow();
                if (n > 0) {
                    ctx.log("[定时任务] 标记爽约 " + n + " 条");
                }
            } catch (Exception e) {
                ctx.log("[定时任务] 爽约标记失败", e);
            }
        }, 1, 60 * 24, TimeUnit.MINUTES);

        ctx.log("[AppContextListener] 系统启动完成");
    }

    @Override
    public void contextDestroyed(ServletContextEvent sce) {
        if (scheduler != null) {
            scheduler.shutdownNow();
        }
        DBUtil.shutdown();
        sce.getServletContext().log("[AppContextListener] 连接池已关闭");
    }
}
