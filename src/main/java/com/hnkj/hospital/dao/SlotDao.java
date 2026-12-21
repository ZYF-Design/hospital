package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Slot;

import java.sql.Connection;
import java.util.List;

/**
 * 号源 DAO —— 并发控制的核心都在这里。
 * <p>
 * 扣号用「带条件更新」而不是「先查再改」：
 * <pre>
 *   UPDATE t_slot SET status = 1, version = version + 1
 *    WHERE id = ? AND status = 0 AND version = ?
 * </pre>
 * 数据库在行锁内完成「判断 + 修改」，两条线程抢同一个号时只有一条能拿到
 * 影响行数 1，另一条得到 0，立即知道「被抢了」。这就是乐观锁的本意：
 * 不加悲观锁，靠版本号/状态条件保证正确性，代价是失败方要重试或提示。
 */
public class SlotDao extends BaseDao {

    private static final RowMapper<Slot> MAPPER = rs -> {
        Slot s = new Slot();
        s.setId(rs.getInt("id"));
        s.setScheduleId(rs.getInt("schedule_id"));
        s.setDoctorId(rs.getInt("doctor_id"));
        s.setDeptId(rs.getInt("dept_id"));
        s.setWorkDate(dateStr(rs, "work_date"));
        s.setPeriod(rs.getInt("period"));
        s.setSeqNo(rs.getInt("seq_no"));
        s.setFee(rs.getBigDecimal("fee"));
        s.setStatus(rs.getInt("status"));
        s.setVersion(rs.getInt("version"));
        return s;
    };

    public Slot findById(int id) {
        return queryOne("SELECT * FROM t_slot WHERE id = ?", MAPPER, id);
    }

    /** 某排班下全部号源（后台查看、演示并发用） */
    public List<Slot> listBySchedule(int scheduleId) {
        return queryList("SELECT * FROM t_slot WHERE schedule_id = ? ORDER BY seq_no", MAPPER, scheduleId);
    }

    /** 患者端：某医生某天某时段的可用号源 */
    public List<Slot> listAvailable(int doctorId, String workDate, int period) {
        return queryList("SELECT * FROM t_slot WHERE doctor_id = ? AND work_date = ? AND period = ? "
                + "AND status = 0 ORDER BY seq_no", MAPPER, doctorId, workDate, period);
    }

    public int countBySchedule(int scheduleId) {
        return (int) queryLong("SELECT COUNT(*) FROM t_slot WHERE schedule_id = ?", scheduleId);
    }

    public int countAvailable(int doctorId, String workDate, int period) {
        return (int) queryLong("SELECT COUNT(*) FROM t_slot WHERE doctor_id = ? AND work_date = ? "
                + "AND period = ? AND status = 0", doctorId, workDate, period);
    }

    /**
     * 一次查出某医生一段时间内每个排班的可用号数，避免「循环里逐条查」（N+1 查询）。
     * 返回 scheduleId -> 可用号数
     */
    public java.util.Map<Integer, Integer> availableCountBySchedule(int doctorId, String from, String to) {
        java.util.Map<Integer, Integer> map = new java.util.HashMap<>();
        java.util.List<Object[]> rows = queryList(
                "SELECT schedule_id, COUNT(*) AS c FROM t_slot WHERE doctor_id = ? AND work_date BETWEEN ? AND ? "
                        + "AND status = 0 GROUP BY schedule_id",
                rs -> new Object[]{rs.getInt("schedule_id"), rs.getInt("c")}, doctorId, from, to);
        for (Object[] row : rows) {
            map.put((Integer) row[0], (Integer) row[1]);
        }
        return map;
    }

    /** 批量生成号源：一个班次 N 个号 */
    public void batchInsert(Connection conn, int scheduleId, int doctorId, int deptId,
                            String workDate, int period, int maxNum, java.math.BigDecimal fee) {
        for (int seq = 1; seq <= maxNum; seq++) {
            update(conn, "INSERT INTO t_slot (schedule_id, doctor_id, dept_id, work_date, period, seq_no, fee, status, version) "
                            + "VALUES (?, ?, ?, ?, ?, ?, ?, 0, 0)",
                    scheduleId, doctorId, deptId, workDate, period, seq, fee);
        }
    }

    /**
     * 占号（CAS）：返回 1 表示抢号成功，0 表示这个号已经不属于你了。
     */
    public int takeSlot(Connection conn, int slotId, int expectedVersion) {
        return update(conn, "UPDATE t_slot SET status = 1, version = version + 1 "
                + "WHERE id = ? AND status = 0 AND version = ?", slotId, expectedVersion);
    }

    /** 退号：把号源放回可用池，同样带状态条件，防止重复退 */
    public int releaseSlot(Connection conn, int slotId) {
        return update(conn, "UPDATE t_slot SET status = 0, version = version + 1 "
                + "WHERE id = ? AND status = 1", slotId);
    }

    /** 接诊后号源置为已就诊 */
    public int markVisited(Connection conn, int slotId) {
        return update(conn, "UPDATE t_slot SET status = 2, version = version + 1 "
                + "WHERE id = ? AND status = 1", slotId);
    }

    /** 恢复出诊：把该班次被停诊（status=3）的号源放回可用池 */
    public int restoreStopped(Connection conn, int scheduleId) {
        return update(conn, "UPDATE t_slot SET status = 0 WHERE schedule_id = ? AND status = 3", scheduleId);
    }

    /** 删除排班时先清掉它名下的号源（仅在无人预约时允许） */
    public int deleteBySchedule(Connection conn, int scheduleId) {
        return update(conn, "DELETE FROM t_slot WHERE schedule_id = ?", scheduleId);
    }
}
