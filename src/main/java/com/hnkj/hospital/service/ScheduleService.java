package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.ScheduleDao;
import com.hnkj.hospital.dao.SlotDao;
import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.entity.Schedule;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.DBUtil;
import com.hnkj.hospital.util.Page;

import java.sql.Connection;
import java.time.LocalDate;
import java.util.List;

/**
 * 排班与号源服务（模块②「号源管理」）。
 * <p>
 * 号源生成必须与排班插入在同一个事务里：
 * 如果排班写成功、号源写失败，患者端会看到「有排班但一个号都没有」，
 * 属于典型的数据不一致，而且很难事后发现。
 */
public class ScheduleService {

    private final ScheduleDao scheduleDao = new ScheduleDao();
    private final SlotDao slotDao = new SlotDao();
    private final BaseDataService baseDataService = new BaseDataService();

    public Page<Schedule> page(Integer doctorId, String dateFrom, String dateTo, int pageNo, int pageSize) {
        return scheduleDao.page(doctorId, dateFrom, dateTo, pageNo, pageSize);
    }

    public Schedule findById(int id) {
        Schedule s = scheduleDao.findById(id);
        if (s == null) {
            throw new BizException("排班不存在");
        }
        return s;
    }

    /**
     * 新建排班并同时生成号源（一个事务）。
     */
    public void createSchedule(int doctorId, String workDate, int period, int maxNum) {
        if (workDate == null || workDate.isEmpty()) {
            throw new BizException("请选择出诊日期");
        }
        LocalDate date;
        try {
            date = LocalDate.parse(workDate);
        } catch (Exception e) {
            throw new BizException("日期格式应为 yyyy-MM-dd");
        }
        if (date.isBefore(LocalDate.now())) {
            throw new BizException("不能为过去的日期排班");
        }
        if (date.isAfter(LocalDate.now().plusDays(30))) {
            throw new BizException("最多只能排未来 30 天的班");
        }
        if (period != 1 && period != 2) {
            throw new BizException("时段只能是上午或下午");
        }
        if (maxNum < 1 || maxNum > 50) {
            throw new BizException("号源数需在 1—50 之间");
        }
        if (scheduleDao.exists(doctorId, workDate, period)) {
            throw new BizException("该医生当天" + (period == 2 ? "下午" : "上午") + "已排班，请勿重复");
        }

        Doctor doctor = baseDataService.findDoctor(doctorId);

        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            Schedule s = new Schedule();
            s.setDoctorId(doctorId);
            s.setDeptId(doctor.getDeptId());
            s.setWorkDate(workDate);
            s.setPeriod(period);
            s.setMaxNum(maxNum);
            s.setFee(doctor.getRegFee());
            s.setStatus(1);
            int scheduleId = scheduleDao.insert(conn, s);

            slotDao.batchInsert(conn, scheduleId, doctorId, doctor.getDeptId(),
                    workDate, period, maxNum, doctor.getRegFee());

            conn.commit();
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            if (String.valueOf(e.getMessage()).contains("Duplicate")) {
                throw new BizException("该医生当天该时段已排班（数据库唯一索引拦截）");
            }
            throw new BizException("排班失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 补生成号源：已经有号源的班次直接拒绝，保证幂等 */
    public int generateSlots(int scheduleId) {
        Schedule s = findById(scheduleId);
        if (slotDao.countBySchedule(scheduleId) > 0) {
            throw new BizException("该班次已生成号源，无需重复生成");
        }
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);
            slotDao.batchInsert(conn, s.getId(), s.getDoctorId(), s.getDeptId(),
                    s.getWorkDate(), s.getPeriod(), s.getMaxNum(), s.getFee());
            conn.commit();
            return s.getMaxNum();
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("生成号源失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /**
     * 停诊：排班置停诊 + 把「还没被约走」的号置为 status=3。
     * 已预约的号不动——患者手上已经有号了，停诊要走改约/退号流程，
     * 直接抹掉会让患者白跑一趟。
     */
    public void stop(int scheduleId) {
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);
            scheduleDao.updateStatus(scheduleId, 0);
            scheduleDao.stopAvailableSlots(scheduleId);
            conn.commit();
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("停诊失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 恢复出诊：把停诊的号源放回可用状态 */
    public void resume(int scheduleId) {
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);
            scheduleDao.updateStatus(scheduleId, 1);
            int n = slotDao.restoreStopped(conn, scheduleId);
            conn.commit();
            System.out.println("[ScheduleService] 恢复出诊，号源恢复 " + n + " 个");
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("恢复出诊失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    public void delete(int scheduleId) {
        if (findById(scheduleId).getBookedCount() > 0) {
            throw new BizException("该班次已有患者预约，不能删除，只能停诊");
        }
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);
            slotDao.deleteBySchedule(conn, scheduleId);
            scheduleDao.deleteById(scheduleId);
            conn.commit();
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("删除排班失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 患者端：医生未来 7 天排班（含余号） */
    public List<Schedule> upcoming(int doctorId) {
        String from = LocalDate.now().toString();
        String to = LocalDate.now().plusDays(6).toString();
        List<Schedule> list = scheduleDao.listUpcoming(doctorId, from, to);
        // 一条聚合 SQL 拿到每个班次的可用号数，再回填到对象上（避免循环查库）
        java.util.Map<Integer, Integer> counts = slotDao.availableCountBySchedule(doctorId, from, to);
        for (Schedule s : list) {
            s.setAvailableCount(counts.getOrDefault(s.getId(), 0));
        }
        return list;
    }

    public List<com.hnkj.hospital.entity.Slot> availableSlots(int doctorId, String workDate, int period) {
        return slotDao.listAvailable(doctorId, workDate, period);
    }

    /** 某班次全部号源（含已约、已就诊、停诊），用于后台查看与并发演示 */
    public List<com.hnkj.hospital.entity.Slot> listSlots(int scheduleId) {
        return slotDao.listBySchedule(scheduleId);
    }

    private void rollback(Connection conn) {
        if (conn != null) {
            try {
                conn.rollback();
            } catch (Exception ignored) {
            }
        }
    }

    private void closeAndRestore(Connection conn) {
        if (conn != null) {
            try {
                conn.setAutoCommit(true);
            } catch (Exception ignored) {
            }
            DBUtil.close(conn);
        }
    }
}
