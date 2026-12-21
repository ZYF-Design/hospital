package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Schedule;
import com.hnkj.hospital.util.Page;

import java.sql.Connection;
import java.util.ArrayList;
import java.util.List;

/**
 * 排班 DAO。
 * 列表里「已生成号源数 / 已约数」用相关子查询取，一条 SQL 出结果，
 * 避免在 Service 里循环查库（N+1 查询问题）。
 */
public class ScheduleDao extends BaseDao {

    private static final String BASE_SELECT =
            "SELECT s.*, d.name AS doctor_name, dp.name AS dept_name, "
                    + " (SELECT COUNT(*) FROM t_slot sl WHERE sl.schedule_id = s.id) AS slot_count, "
                    + " (SELECT COUNT(*) FROM t_slot sl WHERE sl.schedule_id = s.id AND sl.status <> 0) AS booked_count "
                    + "FROM t_schedule s "
                    + "JOIN t_doctor d ON d.id = s.doctor_id "
                    + "JOIN t_department dp ON dp.id = s.dept_id ";

    private static final RowMapper<Schedule> MAPPER = rs -> {
        Schedule s = new Schedule();
        s.setId(rs.getInt("id"));
        s.setDoctorId(rs.getInt("doctor_id"));
        s.setDeptId(rs.getInt("dept_id"));
        s.setWorkDate(dateStr(rs, "work_date"));
        s.setPeriod(rs.getInt("period"));
        s.setMaxNum(rs.getInt("max_num"));
        s.setFee(rs.getBigDecimal("fee"));
        s.setStatus(rs.getInt("status"));
        s.setDoctorName(rs.getString("doctor_name"));
        s.setDeptName(rs.getString("dept_name"));
        s.setSlotCount(rs.getInt("slot_count"));
        s.setBookedCount(rs.getInt("booked_count"));
        return s;
    };

    public Page<Schedule> page(Integer doctorId, String dateFrom, String dateTo, int pageNo, int pageSize) {
        StringBuilder where = new StringBuilder(" WHERE 1 = 1 ");
        List<Object> params = new ArrayList<>();
        if (doctorId != null && doctorId > 0) {
            where.append(" AND s.doctor_id = ? ");
            params.add(doctorId);
        }
        if (dateFrom != null && !dateFrom.isEmpty()) {
            where.append(" AND s.work_date >= ? ");
            params.add(dateFrom);
        }
        if (dateTo != null && !dateTo.isEmpty()) {
            where.append(" AND s.work_date <= ? ");
            params.add(dateTo);
        }

        Page<Schedule> page = new Page<>(pageNo, pageSize);
        page.setTotal(queryLong("SELECT COUNT(*) FROM t_schedule s " + where, params.toArray()));

        params.add(page.getPageSize());
        params.add(page.getOffset());
        page.setList(queryList(BASE_SELECT + where + " ORDER BY s.work_date DESC, s.period, s.doctor_id LIMIT ? OFFSET ?",
                MAPPER, params.toArray()));
        return page;
    }

    /** 患者端：某医生从今天起 N 天内的排班（只看正常出诊） */
    public List<Schedule> listUpcoming(int doctorId, String fromDate, String toDate) {
        return queryList(BASE_SELECT + "WHERE s.doctor_id = ? AND s.work_date BETWEEN ? AND ? AND s.status = 1 "
                + "ORDER BY s.work_date, s.period", MAPPER, doctorId, fromDate, toDate);
    }

    public Schedule findById(int id) {
        return queryOne(BASE_SELECT + "WHERE s.id = ?", MAPPER, id);
    }

    /** 判断是否已排过同一医生同一天同一时段（数据库还有唯一索引兜底） */
    public boolean exists(int doctorId, String workDate, int period) {
        return queryLong("SELECT COUNT(*) FROM t_schedule WHERE doctor_id = ? AND work_date = ? AND period = ?",
                doctorId, workDate, period) > 0;
    }

    public int insert(Connection conn, Schedule s) {
        return insertReturnKey(conn,
                "INSERT INTO t_schedule (doctor_id, dept_id, work_date, period, max_num, fee, status) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?)",
                s.getDoctorId(), s.getDeptId(), s.getWorkDate(), s.getPeriod(),
                s.getMaxNum(), s.getFee(), s.getStatus());
    }

    public int updateStatus(int id, int status) {
        return update("UPDATE t_schedule SET status = ? WHERE id = ?", status, id);
    }

    public int updateMaxNum(int id, int maxNum) {
        return update("UPDATE t_schedule SET max_num = ? WHERE id = ?", maxNum, id);
    }

    public int deleteById(int id) {
        return update("DELETE FROM t_schedule WHERE id = ?", id);
    }

    /** 停诊时把该班次还没被约走的号一并置为停诊（status=3），已约的不动 */
    public int stopAvailableSlots(int scheduleId) {
        return update("UPDATE t_slot SET status = 3 WHERE schedule_id = ? AND status = 0", scheduleId);
    }
}
