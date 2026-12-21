package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.util.Page;

import java.util.ArrayList;
import java.util.List;

/**
 * 医生 DAO：含「按科室 + 关键字」的组合分页查询（基础能力 2）。
 * 条件与参数用两个 List 同步收集，避免拼接字符串带来的注入风险。
 */
public class DoctorDao extends BaseDao {

    private static final String BASE_SELECT =
            "SELECT d.*, dp.name AS dept_name, u.username FROM t_doctor d "
                    + "LEFT JOIN t_department dp ON dp.id = d.dept_id "
                    + "LEFT JOIN t_user u ON u.id = d.user_id ";

    private static final RowMapper<Doctor> MAPPER = rs -> {
        Doctor d = new Doctor();
        d.setId(rs.getInt("id"));
        d.setUserId(rs.getInt("user_id"));
        d.setDeptId(rs.getInt("dept_id"));
        d.setName(rs.getString("name"));
        d.setTitle(rs.getString("title"));
        d.setSpecialty(rs.getString("specialty"));
        d.setIntro(rs.getString("intro"));
        d.setAvatar(rs.getString("avatar"));
        d.setRegFee(rs.getBigDecimal("reg_fee"));
        d.setStatus(rs.getInt("status"));
        d.setDeptName(rs.getString("dept_name"));
        d.setUsername(rs.getString("username"));
        return d;
    };

    /**
     * 组合条件分页：科室（可空）+ 姓名/擅长模糊匹配（可空）+ 状态（可空）
     */
    public Page<Doctor> page(Integer deptId, String keyword, Integer status, int pageNo, int pageSize) {
        StringBuilder where = new StringBuilder(" WHERE 1 = 1 ");
        List<Object> params = new ArrayList<>();
        if (deptId != null && deptId > 0) {
            where.append(" AND d.dept_id = ? ");
            params.add(deptId);
        }
        if (keyword != null && !keyword.isEmpty()) {
            where.append(" AND (d.name LIKE ? OR d.specialty LIKE ?) ");
            params.add("%" + keyword + "%");
            params.add("%" + keyword + "%");
        }
        if (status != null) {
            where.append(" AND d.status = ? ");
            params.add(status);
        }

        Page<Doctor> page = new Page<>(pageNo, pageSize);
        long total = queryLong("SELECT COUNT(*) FROM t_doctor d " + where, params.toArray());
        page.setTotal(total);

        params.add(page.getPageSize());
        params.add(page.getOffset());
        page.setList(queryList(BASE_SELECT + where + " ORDER BY d.status DESC, d.id LIMIT ? OFFSET ?",
                MAPPER, params.toArray()));
        return page;
    }

    /** 患者端：某科室下在岗医生 */
    public List<Doctor> listByDept(int deptId) {
        return queryList(BASE_SELECT + "WHERE d.dept_id = ? AND d.status = 1 ORDER BY d.id", MAPPER, deptId);
    }

    /**
     * 科室及其子科室的全部在岗医生。
     * 一级科室（如「内科」）本身不挂医生，医生都挂在二级科室，
     * 所以患者点一级科室时要用 IN 把下属科室一并查出来，否则会显示「暂无医生」。
     */
    public List<Doctor> listByDeptIds(List<Integer> deptIds) {
        if (deptIds == null || deptIds.isEmpty()) {
            return new ArrayList<>();
        }
        StringBuilder in = new StringBuilder();
        for (int i = 0; i < deptIds.size(); i++) {
            in.append(i == 0 ? "?" : ",?");
        }
        List<Object> params = new ArrayList<>(deptIds);
        return queryList(BASE_SELECT + "WHERE d.dept_id IN (" + in + ") AND d.status = 1 ORDER BY d.dept_id, d.id",
                MAPPER, params.toArray());
    }

    public List<Doctor> listAllEnabled() {
        return queryList(BASE_SELECT + "WHERE d.status = 1 ORDER BY d.id", MAPPER);
    }

    public Doctor findById(int id) {
        return queryOne(BASE_SELECT + "WHERE d.id = ?", MAPPER, id);
    }

    public Doctor findByUserId(int userId) {
        return queryOne(BASE_SELECT + "WHERE d.user_id = ?", MAPPER, userId);
    }

    public int insert(Doctor d) {
        return insertReturnKey(
                "INSERT INTO t_doctor (user_id, dept_id, name, title, specialty, intro, avatar, reg_fee, status) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                d.getUserId(), d.getDeptId(), d.getName(), d.getTitle(), d.getSpecialty(),
                d.getIntro(), d.getAvatar(), d.getRegFee(), d.getStatus());
    }

    public int updateDoctor(Doctor d) {
        return update("UPDATE t_doctor SET dept_id = ?, name = ?, title = ?, specialty = ?, intro = ?, "
                        + "reg_fee = ?, status = ? WHERE id = ?",
                d.getDeptId(), d.getName(), d.getTitle(), d.getSpecialty(), d.getIntro(),
                d.getRegFee(), d.getStatus(), d.getId());
    }

    public int updateAvatar(int doctorId, String avatar) {
        return update("UPDATE t_doctor SET avatar = ? WHERE id = ?", avatar, doctorId);
    }

    public int deleteById(int id) {
        return update("DELETE FROM t_doctor WHERE id = ?", id);
    }

    public int countSchedules(int doctorId) {
        return (int) queryLong("SELECT COUNT(*) FROM t_schedule WHERE doctor_id = ?", doctorId);
    }

    /** 新建医生档案时可选用的账号：角色为 DOCTOR 且还没绑定医生档案 */
    public List<com.hnkj.hospital.entity.User> listUnboundDoctorUsers() {
        return queryList("SELECT u.* FROM t_user u LEFT JOIN t_doctor d ON d.user_id = u.id "
                        + "WHERE u.role = 'DOCTOR' AND d.id IS NULL ORDER BY u.id",
                rs -> {
                    com.hnkj.hospital.entity.User u = new com.hnkj.hospital.entity.User();
                    u.setId(rs.getInt("id"));
                    u.setUsername(rs.getString("username"));
                    u.setRealName(rs.getString("real_name"));
                    u.setRole(rs.getString("role"));
                    return u;
                });
    }
}
