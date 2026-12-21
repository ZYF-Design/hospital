package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Department;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 科室 DAO：树形结构在内存里组装（数据量只有几十条，没必要递归查库）。
 */
public class DepartmentDao extends BaseDao {

    private static final RowMapper<Department> MAPPER = rs -> {
        Department d = new Department();
        d.setId(rs.getInt("id"));
        d.setParentId(rs.getInt("parent_id"));
        d.setName(rs.getString("name"));
        d.setCode(rs.getString("code"));
        d.setLocation(rs.getString("location"));
        d.setIntro(rs.getString("intro"));
        d.setSortNo(rs.getInt("sort_no"));
        d.setStatus(rs.getInt("status"));
        return d;
    };

    public List<Department> findAll() {
        return queryList("SELECT * FROM t_department ORDER BY sort_no, id", MAPPER);
    }

    public List<Department> findEnabled() {
        return queryList("SELECT * FROM t_department WHERE status = 1 ORDER BY sort_no, id", MAPPER);
    }

    public Department findById(int id) {
        return queryOne("SELECT * FROM t_department WHERE id = ?", MAPPER, id);
    }

    public int insert(Department d) {
        return update("INSERT INTO t_department (parent_id, name, code, location, intro, sort_no, status) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?)",
                d.getParentId(), d.getName(), d.getCode(), d.getLocation(), d.getIntro(),
                d.getSortNo(), d.getStatus());
    }

    public int updateDept(Department d) {
        return update("UPDATE t_department SET parent_id = ?, name = ?, code = ?, location = ?, intro = ?, "
                        + "sort_no = ?, status = ? WHERE id = ?",
                d.getParentId(), d.getName(), d.getCode(), d.getLocation(), d.getIntro(),
                d.getSortNo(), d.getStatus(), d.getId());
    }

    /** 删除前必须确认无子科室、无医生，避免出现孤儿数据（Service 里先查再删） */
    public int deleteById(int id) {
        return update("DELETE FROM t_department WHERE id = ?", id);
    }

    public int countChildren(int id) {
        return (int) queryLong("SELECT COUNT(*) FROM t_department WHERE parent_id = ?", id);
    }

    public int countDoctors(int id) {
        return (int) queryLong("SELECT COUNT(*) FROM t_doctor WHERE dept_id = ?", id);
    }

    /** 删除前确认无排班记录（外键 fk_sched_dept 也会拦截，这里提前给出友好提示） */
    public int countSchedules(int id) {
        return (int) queryLong("SELECT COUNT(*) FROM t_schedule WHERE dept_id = ?", id);
    }

    /** 每个科室的在职医生数，用于科室卡片展示 */
    public Map<Integer, Integer> countDoctorGroup() {
        Map<Integer, Integer> map = new HashMap<>();
        List<Object[]> rows = queryList("SELECT dept_id, COUNT(*) AS c FROM t_doctor WHERE status = 1 GROUP BY dept_id",
                rs -> new Object[]{rs.getInt(1), rs.getInt(2)});
        for (Object[] row : rows) {
            map.put((Integer) row[0], (Integer) row[1]);
        }
        return map;
    }
}
