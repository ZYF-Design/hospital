package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.PatientDao;
import com.hnkj.hospital.dao.UserDao;
import com.hnkj.hospital.entity.Patient;
import com.hnkj.hospital.entity.User;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.DBUtil;
import com.hnkj.hospital.util.MD5Util;

import java.sql.Connection;
import java.sql.SQLException;

/**
 * 用户服务：注册、登录、头像。
 * <p>
 * 校验分两层：前端 required/maxlength 只负责体验，真正的把关在这里——
 * 因为请求可以被绕过浏览器直接伪造，后端不校验等于没校验。
 */
public class UserService {

    private final UserDao userDao = new UserDao();
    private final PatientDao patientDao = new PatientDao();

    /**
     * 注册：只开放患者注册（医生与挂号员账号由管理员在后台建），
     * 同时自动创建一条「本人」就诊人档案，避免挂号时还要先填一遍。
     */
    public User register(String username, String rawPassword, String confirmPassword,
                         String realName, String phone, String idCard, int gender) {
        checkUsername(username);
        checkPassword(rawPassword, confirmPassword);
        if (realName == null || realName.isEmpty() || realName.length() > 32) {
            throw new BizException("姓名不能为空且不超过 32 个字符");
        }
        if (phone != null && !phone.isEmpty() && !phone.matches("^1[3-9]\\d{9}$")) {
            throw new BizException("手机号格式不正确");
        }
        if (idCard != null && !idCard.isEmpty() && !idCard.matches("^\\d{17}[\\dXx]$")) {
            throw new BizException("身份证号应为 18 位");
        }

        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            if (userDao.existsUsername(conn, username)) {
                throw new BizException("账号 " + username + " 已被注册");
            }
            User u = new User();
            u.setUsername(username);
            u.setPassword(MD5Util.encrypt(rawPassword, username));
            u.setRealName(realName);
            u.setPhone(phone);
            u.setIdCard(idCard);
            u.setGender(gender);
            u.setRole("PATIENT");
            u.setStatus(1);
            int userId = userDao.insert(conn, u);
            u.setId(userId);

            // 同步建立本人就诊人档案（同一事务，避免出现「有账号没档案」）
            if (idCard != null && !idCard.isEmpty()) {
                Patient p = new Patient();
                p.setUserId(userId);
                p.setName(realName);
                p.setIdCard(idCard);
                p.setGender(gender);
                p.setPhone(phone);
                p.setRelation("本人");
                patientDao.insert(p);
            }

            conn.commit();
            u.setPassword(null);
            return u;
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("注册失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 登录：校验账号、密码、状态，写登录日志 */
    public User login(String username, String rawPassword, String ip) {
        if (username == null || username.isEmpty() || rawPassword == null || rawPassword.isEmpty()) {
            throw new BizException("账号和密码不能为空");
        }
        User u = userDao.findByUsername(username);
        if (u == null) {
            userDao.insertLoginLog(null, username, ip, "FAIL");
            throw new BizException("账号或密码错误");
        }
        if (!MD5Util.matches(rawPassword, username, u.getPassword())) {
            userDao.insertLoginLog(u.getId(), username, ip, "FAIL");
            throw new BizException("账号或密码错误");
        }
        if (u.getStatus() == null || u.getStatus() != 1) {
            userDao.insertLoginLog(u.getId(), username, ip, "FAIL");
            throw new BizException("账号已被禁用，请联系管理员");
        }
        userDao.insertLoginLog(u.getId(), username, ip, "SUCCESS");
        u.setPassword(null);
        return u;
    }

    public User findById(int id) {
        User u = userDao.findById(id);
        if (u != null) {
            u.setPassword(null);
        }
        return u;
    }

    /**
     * 后台开通医生 / 挂号员账号（只有管理员能用，注册页不开放这两个角色）。
     */
    public User createStaff(String username, String rawPassword, String realName, String role) {
        checkUsername(username);
        if (rawPassword == null || rawPassword.length() < 6) {
            throw new BizException("初始密码不能少于 6 位");
        }
        if (!"DOCTOR".equals(role) && !"ADMIN".equals(role)) {
            throw new BizException("角色只能是 DOCTOR 或 ADMIN");
        }
        if (userDao.findByUsername(username) != null) {
            throw new BizException("账号 " + username + " 已存在");
        }
        User u = new User();
        u.setUsername(username);
        u.setPassword(MD5Util.encrypt(rawPassword, username));
        u.setRealName(realName == null ? username : realName);
        u.setRole(role);
        u.setStatus(1);
        u.setGender(0);
        u.setId(userDao.insertReturnKey(
                "INSERT INTO t_user (username, password, real_name, phone, id_card, gender, role, status) "
                        + "VALUES (?, ?, ?, NULL, NULL, 0, ?, 1)",
                u.getUsername(), u.getPassword(), u.getRealName(), u.getRole()));
        u.setPassword(null);
        return u;
    }

    public void updateAvatar(int userId, String avatar) {
        userDao.updateAvatar(userId, avatar);
    }

    private void checkUsername(String username) {
        if (username == null || !username.matches("^[a-zA-Z][a-zA-Z0-9_]{3,19}$")) {
            throw new BizException("账号需以字母开头，4—20 位字母、数字或下划线");
        }
    }

    private void checkPassword(String pwd, String confirm) {
        if (pwd == null || pwd.length() < 6 || pwd.length() > 20) {
            throw new BizException("密码长度需为 6—20 位");
        }
        if (!pwd.equals(confirm)) {
            throw new BizException("两次输入的密码不一致");
        }
    }

    private void rollback(Connection conn) {
        if (conn != null) {
            try {
                conn.rollback();
            } catch (SQLException ignored) {
            }
        }
    }

    private void closeAndRestore(Connection conn) {
        if (conn != null) {
            try {
                conn.setAutoCommit(true);
            } catch (SQLException ignored) {
            }
            DBUtil.close(conn);
        }
    }
}
