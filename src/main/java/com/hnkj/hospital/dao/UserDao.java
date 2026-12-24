package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.User;

import java.sql.Connection;

/**
 * 用户 DAO：登录、注册、头像、登录日志。
 */
public class UserDao extends BaseDao {

    private static final RowMapper<User> MAPPER = rs -> {
        User u = new User();
        u.setId(rs.getInt("id"));
        u.setUsername(rs.getString("username"));
        u.setPassword(rs.getString("password"));
        u.setRealName(rs.getString("real_name"));
        u.setPhone(rs.getString("phone"));
        u.setIdCard(rs.getString("id_card"));
        u.setGender(rs.getInt("gender"));
        u.setRole(rs.getString("role"));
        u.setStatus(rs.getInt("status"));
        u.setAvatar(rs.getString("avatar"));
        u.setCreateTime(timeStr(rs, "create_time"));
        return u;
    };

    public User findByUsername(String username) {
        return queryOne("SELECT * FROM t_user WHERE username = ?", MAPPER, username);
    }

    public User findById(int id) {
        return queryOne("SELECT * FROM t_user WHERE id = ?", MAPPER, id);
    }

    public boolean existsUsername(Connection conn, String username) {
        return queryLong(conn, "SELECT COUNT(*) FROM t_user WHERE username = ?", username) > 0;
    }

    public int insert(Connection conn, User u) {
        return insertReturnKey(conn,
                "INSERT INTO t_user (username, password, real_name, phone, id_card, gender, role, status, avatar) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                u.getUsername(), u.getPassword(), u.getRealName(), u.getPhone(), u.getIdCard(),
                u.getGender(), u.getRole(), u.getStatus(), u.getAvatar());
    }

    public int updateAvatar(int userId, String avatar) {
        return update("UPDATE t_user SET avatar = ? WHERE id = ?", avatar, userId);
    }

    public int updatePassword(int userId, String encrypted) {
        return update("UPDATE t_user SET password = ? WHERE id = ?", encrypted, userId);
    }

    /** 登录日志（基础能力 7：记录登录信息） */
    public void insertLoginLog(Integer userId, String username, String ip, String result) {
        update("INSERT INTO t_login_log (user_id, username, ip, result) VALUES (?, ?, ?, ?)",
                userId, username, ip, result);
    }
}
