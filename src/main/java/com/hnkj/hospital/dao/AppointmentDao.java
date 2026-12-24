package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Appointment;
import com.hnkj.hospital.util.Page;

import java.sql.Connection;
import java.util.ArrayList;
import java.util.List;

/**
 * 预约单 DAO。
 * <p>
 * 状态迁移一律写成「UPDATE ... WHERE id = ? AND status = '旧状态'」，
 * 影响行数为 0 就说明状态已经被别人改过（例如患者取消的同时医生点了接诊），
 * 直接抛业务异常，不会出现「取消后又被接诊」这种脏数据。
 */
public class AppointmentDao extends BaseDao {

    private static final String BASE_SELECT =
            "SELECT a.*, p.name AS patient_name, p.id_card AS patient_id_card, p.gender AS patient_gender, "
                    + " d.name AS doctor_name, d.title AS doctor_title, dp.name AS dept_name "
                    + "FROM t_appointment a "
                    + "JOIN t_patient p ON p.id = a.patient_id "
                    + "JOIN t_doctor d ON d.id = a.doctor_id "
                    + "JOIN t_department dp ON dp.id = a.dept_id ";

    private static final RowMapper<Appointment> MAPPER = rs -> {
        Appointment a = new Appointment();
        a.setId(rs.getInt("id"));
        a.setOrderNo(rs.getString("order_no"));
        a.setUserId(rs.getInt("user_id"));
        a.setPatientId(rs.getInt("patient_id"));
        a.setDoctorId(rs.getInt("doctor_id"));
        a.setDeptId(rs.getInt("dept_id"));
        a.setSlotId(rs.getInt("slot_id"));
        a.setWorkDate(dateStr(rs, "work_date"));
        a.setPeriod(rs.getInt("period"));
        a.setSeqNo(rs.getInt("seq_no"));
        a.setFee(rs.getBigDecimal("fee"));
        a.setStatus(rs.getString("status"));
        a.setCreateTime(timeStr(rs, "create_time"));
        a.setVisitTime(timeStr(rs, "visit_time"));
        a.setCancelTime(timeStr(rs, "cancel_time"));
        a.setPatientName(rs.getString("patient_name"));
        a.setPatientIdCard(rs.getString("patient_id_card"));
        a.setPatientGender(rs.getInt("patient_gender"));
        a.setDoctorName(rs.getString("doctor_name"));
        a.setDoctorTitle(rs.getString("doctor_title"));
        a.setDeptName(rs.getString("dept_name"));
        return a;
    };

    public int insert(Connection conn, Appointment a) {
        return insertReturnKey(conn,
                "INSERT INTO t_appointment (order_no, user_id, patient_id, doctor_id, dept_id, slot_id, "
                        + "work_date, period, seq_no, fee, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                a.getOrderNo(), a.getUserId(), a.getPatientId(), a.getDoctorId(), a.getDeptId(), a.getSlotId(),
                a.getWorkDate(), a.getPeriod(), a.getSeqNo(), a.getFee(), a.getStatus());
    }

    public Appointment findById(int id) {
        return queryOne(BASE_SELECT + "WHERE a.id = ?", MAPPER, id);
    }

    public Appointment findBySlot(int slotId) {
        return queryOne(BASE_SELECT + "WHERE a.slot_id = ?", MAPPER, slotId);
    }

    /**
     * 组合条件分页：账号（患者端只看自己）/ 医生（医生工作台）/ 日期区间 / 状态 / 关键字
     */
    public Page<Appointment> page(Integer userId, Integer doctorId, String dateFrom, String dateTo,
                                  String status, String keyword, int pageNo, int pageSize) {
        StringBuilder where = new StringBuilder(" WHERE 1 = 1 ");
        List<Object> params = new ArrayList<>();
        if (userId != null && userId > 0) {
            where.append(" AND a.user_id = ? ");
            params.add(userId);
        }
        if (doctorId != null && doctorId > 0) {
            where.append(" AND a.doctor_id = ? ");
            params.add(doctorId);
        }
        if (dateFrom != null && !dateFrom.isEmpty()) {
            where.append(" AND a.work_date >= ? ");
            params.add(dateFrom);
        }
        if (dateTo != null && !dateTo.isEmpty()) {
            where.append(" AND a.work_date <= ? ");
            params.add(dateTo);
        }
        if (status != null && !status.isEmpty()) {
            where.append(" AND a.status = ? ");
            params.add(status);
        }
        if (keyword != null && !keyword.isEmpty()) {
            where.append(" AND (a.order_no LIKE ? OR p.name LIKE ?) ");
            params.add("%" + keyword + "%");
            params.add("%" + keyword + "%");
        }

        Page<Appointment> page = new Page<>(pageNo, pageSize);
        String countSql = "SELECT COUNT(*) FROM t_appointment a JOIN t_patient p ON p.id = a.patient_id " + where;
        page.setTotal(queryLong(countSql, params.toArray()));

        params.add(page.getPageSize());
        params.add(page.getOffset());
        page.setList(queryList(BASE_SELECT + where + " ORDER BY a.work_date DESC, a.period, a.seq_no LIMIT ? OFFSET ?",
                MAPPER, params.toArray()));
        return page;
    }

    /** 医生工作台：某天该医生的候诊列表 */
    public List<Appointment> listByDoctorAndDate(int doctorId, String workDate, String status) {
        StringBuilder sql = new StringBuilder(BASE_SELECT + "WHERE a.doctor_id = ? AND a.work_date = ? ");
        if (status != null && !status.isEmpty()) {
            sql.append("AND a.status = ? ");
            sql.append("ORDER BY a.period, a.seq_no");
            return queryList(sql.toString(), MAPPER, doctorId, workDate, status);
        }
        sql.append("ORDER BY a.period, a.seq_no");
        return queryList(sql.toString(), MAPPER, doctorId, workDate);
    }

    /** 状态迁移：带旧状态条件，返回影响行数 */
    public int updateStatus(Connection conn, int id, String fromStatus, String toStatus) {
        return update(conn, "UPDATE t_appointment SET status = ? WHERE id = ? AND status = ?",
                toStatus, id, fromStatus);
    }

    public int markVisited(Connection conn, int id) {
        return update(conn, "UPDATE t_appointment SET status = 'VISITED', visit_time = NOW() "
                + "WHERE id = ? AND status = 'BOOKED'", id);
    }

    public int cancel(Connection conn, int id) {
        return update(conn, "UPDATE t_appointment SET status = 'CANCELLED', cancel_time = NOW() "
                + "WHERE id = ? AND status = 'BOOKED'", id);
    }

    public int finish(Connection conn, int id) {
        return update(conn, "UPDATE t_appointment SET status = 'FINISHED' WHERE id = ? AND status = 'VISITED'", id);
    }

    /** 爽约：过期未接诊的自动标记（由定时任务或后台按钮触发） */
    public int markNoShowBefore(String date) {
        return update("UPDATE t_appointment SET status = 'NO_SHOW' WHERE status = 'BOOKED' AND work_date < ?", date);
    }

    public int countToday() {
        return (int) queryLong("SELECT COUNT(*) FROM t_appointment WHERE work_date = CURDATE()");
    }
}
