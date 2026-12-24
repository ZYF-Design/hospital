package com.hnkj.hospital.util;

import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;

import java.io.InputStream;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Properties;

/**
 * 数据库工具类：负责创建唯一的 HikariCP 数据源，并提供连接的获取与释放。
 * <p>
 * 为什么用连接池而不是每次 DriverManager.getConnection：
 * 建立一次 TCP 连接 + 认证要几十毫秒，高并发下频繁建连会拖垮数据库；
 * 连接池把连接复用起来，同时限制最大连接数，防止把 MySQL 的 max_connections 打满。
 * <p>
 * 数据源在 AppContextListener 里随容器启动初始化，随容器关闭释放，
 * 整个应用生命周期内只创建一次。
 */
public final class DBUtil {

    private static volatile HikariDataSource dataSource;

    private DBUtil() {
    }

    /** 读取 db.properties 并初始化连接池（幂等：重复调用不会重建） */
    public static synchronized void init() {
        if (dataSource != null) {
            return;
        }
        try (InputStream in = DBUtil.class.getClassLoader().getResourceAsStream("db.properties")) {
            if (in == null) {
                throw new IllegalStateException("classpath 下找不到 db.properties");
            }
            Properties p = new Properties();
            p.load(in);

            HikariConfig cfg = new HikariConfig();
            cfg.setDriverClassName(p.getProperty("jdbc.driver", "com.mysql.cj.jdbc.Driver"));
            cfg.setJdbcUrl(p.getProperty("jdbc.url"));
            cfg.setUsername(p.getProperty("jdbc.username"));
            cfg.setPassword(p.getProperty("jdbc.password"));
            cfg.setMaximumPoolSize(Integer.parseInt(p.getProperty("pool.maximumPoolSize", "10")));
            cfg.setMinimumIdle(Integer.parseInt(p.getProperty("pool.minimumIdle", "2")));
            cfg.setConnectionTimeout(Long.parseLong(p.getProperty("pool.connectionTimeout", "30000")));
            cfg.setIdleTimeout(Long.parseLong(p.getProperty("pool.idleTimeout", "600000")));
            cfg.setMaxLifetime(Long.parseLong(p.getProperty("pool.maxLifetime", "1800000")));
            cfg.setPoolName("HospitalPool");
            // 启动即建连校验，配置写错时在启动日志里立刻暴露，而不是等到第一个用户点页面
            cfg.setInitializationFailTimeout(1);

            dataSource = new HikariDataSource(cfg);
            System.out.println("[DBUtil] 连接池初始化成功：" + cfg.getJdbcUrl());
        } catch (Exception e) {
            throw new IllegalStateException("数据库连接池初始化失败", e);
        }
    }

    public static Connection getConnection() throws SQLException {
        if (dataSource == null) {
            init();
        }
        return dataSource.getConnection();
    }

    public static void shutdown() {
        if (dataSource != null) {
            dataSource.close();
            dataSource = null;
        }
    }

    /** 静默关闭，用于 finally 块，避免掩盖真正的业务异常 */
    public static void close(AutoCloseable... resources) {
        for (AutoCloseable r : resources) {
            if (r == null) {
                continue;
            }
            try {
                r.close();
            } catch (Exception ignored) {
                // 关闭失败不影响主流程
            }
        }
    }

    /** 常用工具：安静地关闭 ResultSet / Statement */
    static void closeQuietly(ResultSet rs, Statement st) {
        close(rs, st);
    }
}
