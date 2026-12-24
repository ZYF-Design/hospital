package com.hnkj.hospital.dao;

import com.hnkj.hospital.util.DBUtil;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;

/**
 * DAO 基类：把 JDBC 的样板代码（取连接、设参数、遍历结果集、关资源）收敛到一处。
 * <p>
 * 两条铁律：
 * 1) 所有 SQL 一律 PreparedStatement 预编译，参数只用 ? 占位，绝不拼字符串——
 * 这是防 SQL 注入的唯一正确做法；
 * 2) 带 Connection 参数的重载供 Service 在事务里使用，不带参数的走连接池自动提交，
 * 保证「事务由 Service 控制，DAO 只管执行」。
 */
public abstract class BaseDao {

    /** 行映射函数式接口：把一行 ResultSet 变成一个实体 */
    @FunctionalInterface
    public interface RowMapper<T> {
        T map(ResultSet rs) throws SQLException;
    }

    private static final DateTimeFormatter DT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");

    /* ---------------- 事务内使用（Service 传入同一个 Connection） ---------------- */

    public <T> List<T> queryList(Connection conn, String sql, RowMapper<T> mapper, Object... params) {
        List<T> list = new ArrayList<>();
        try (PreparedStatement ps = conn.prepareStatement(sql)) {
            bind(ps, params);
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) {
                    list.add(mapper.map(rs));
                }
            }
        } catch (SQLException e) {
            throw new RuntimeException("查询失败：" + sql, e);
        }
        return list;
    }

    public <T> T queryOne(Connection conn, String sql, RowMapper<T> mapper, Object... params) {
        List<T> list = queryList(conn, sql, mapper, params);
        return list.isEmpty() ? null : list.get(0);
    }

    public int update(Connection conn, String sql, Object... params) {
        try (PreparedStatement ps = conn.prepareStatement(sql)) {
            bind(ps, params);
            return ps.executeUpdate();
        } catch (SQLException e) {
            throw new RuntimeException("更新失败：" + sql, e);
        }
    }

    public long queryLong(Connection conn, String sql, Object... params) {
        try (PreparedStatement ps = conn.prepareStatement(sql)) {
            bind(ps, params);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? rs.getLong(1) : 0L;
            }
        } catch (SQLException e) {
            throw new RuntimeException("统计失败：" + sql, e);
        }
    }

    /** 插入并返回自增主键（处方主表要先拿到 id 才能写明细） */
    public int insertReturnKey(Connection conn, String sql, Object... params) {
        try (PreparedStatement ps = conn.prepareStatement(sql, PreparedStatement.RETURN_GENERATED_KEYS)) {
            bind(ps, params);
            ps.executeUpdate();
            try (ResultSet rs = ps.getGeneratedKeys()) {
                return rs.next() ? rs.getInt(1) : 0;
            }
        } catch (SQLException e) {
            throw new RuntimeException("插入失败：" + sql, e);
        }
    }

    /* ---------------- 非事务使用（自动提交，用完即还） ---------------- */

    public <T> List<T> queryList(String sql, RowMapper<T> mapper, Object... params) {
        try (Connection conn = DBUtil.getConnection()) {
            return queryList(conn, sql, mapper, params);
        } catch (SQLException e) {
            throw new RuntimeException("获取连接失败", e);
        }
    }

    public <T> T queryOne(String sql, RowMapper<T> mapper, Object... params) {
        List<T> list = queryList(sql, mapper, params);
        return list.isEmpty() ? null : list.get(0);
    }

    public int update(String sql, Object... params) {
        try (Connection conn = DBUtil.getConnection()) {
            return update(conn, sql, params);
        } catch (SQLException e) {
            throw new RuntimeException("获取连接失败", e);
        }
    }

    public long queryLong(String sql, Object... params) {
        try (Connection conn = DBUtil.getConnection()) {
            return queryLong(conn, sql, params);
        } catch (SQLException e) {
            throw new RuntimeException("获取连接失败", e);
        }
    }

    public int insertReturnKey(String sql, Object... params) {
        try (Connection conn = DBUtil.getConnection()) {
            return insertReturnKey(conn, sql, params);
        } catch (SQLException e) {
            throw new RuntimeException("获取连接失败", e);
        }
    }

    /* ---------------- 私有工具 ---------------- */

    private void bind(PreparedStatement ps, Object... params) throws SQLException {
        if (params == null) {
            return;
        }
        for (int i = 0; i < params.length; i++) {
            ps.setObject(i + 1, params[i]);
        }
    }

    /** DATE 列 → "yyyy-MM-dd"（null 安全） */
    protected static String dateStr(ResultSet rs, String column) throws SQLException {
        java.sql.Date d = rs.getDate(column);
        return d == null ? null : d.toString();
    }

    /** DATETIME 列 → "yyyy-MM-dd HH:mm"（null 安全） */
    protected static String timeStr(ResultSet rs, String column) throws SQLException {
        Timestamp t = rs.getTimestamp(column);
        return t == null ? null : t.toLocalDateTime().format(DT);
    }
}
