package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.AppointmentDao;
import com.hnkj.hospital.dao.BillDao;
import com.hnkj.hospital.dao.PatientDao;
import com.hnkj.hospital.dao.SlotDao;
import com.hnkj.hospital.entity.Appointment;
import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.entity.Patient;
import com.hnkj.hospital.entity.Slot;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.DBUtil;
import com.hnkj.hospital.util.Page;

import java.sql.Connection;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.concurrent.ThreadLocalRandom;

/**
 * 预约挂号服务（模块③「预约挂号」）—— 整个系统最关键的一段代码。
 * <p>
 * 一次预约要同时做四件事：占号、写预约单、生成挂号费账单、保证号源不被超卖。
 * 四件事必须在一个事务里，任何一步失败整体回滚，否则会出现
 * 「号占了却没有预约单」或「有预约单但号已被人抢走」的脏数据。
 * <p>
 * 并发控制顺序（从强到弱三道闸）：
 * 1) 应用层先查一次号源状态，给出友好提示（挡掉绝大多数重复点击）；
 * 2) 占号用 CAS 更新 status=0 AND version=?，影响行数 0 即失败（挡住并发竞争）；
 * 3) 数据库唯一索引 uk_appt_slot 兜底（挡住任何漏网的重复插入）。
 */
public class RegisterService {

    private static final DateTimeFormatter NO_FMT = DateTimeFormatter.ofPattern("yyyyMMddHHmmss");

    private final SlotDao slotDao = new SlotDao();
    private final AppointmentDao appointmentDao = new AppointmentDao();
    private final PatientDao patientDao = new PatientDao();
    private final BillDao billDao = new BillDao();

    /**
     * 挂号下单
     *
     * @param userId    当前登录账号
     * @param patientId 就诊人（必须属于该账号）
     * @param slotId    号源
     * @return 生成的预约单
     */
    public Appointment book(int userId, int patientId, int slotId) {
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            Patient patient = patientDao.findById(patientId);
            if (patient == null || patient.getUserId() != userId) {
                throw new BizException("就诊人不存在或不属于当前账号");
            }

            Slot slot = slotDao.findById(slotId);
            if (slot == null) {
                throw new BizException("号源不存在");
            }
            if (!slot.isAvailable()) {
                throw new BizException("该号源已被预约，请选择其他号");
            }
            if (LocalDate.parse(slot.getWorkDate()).isBefore(LocalDate.now())) {
                throw new BizException("不能预约过去的号源");
            }
            // 同一就诊人同一天同一时段只能挂一个号，避免占号
            long dup = appointmentDao.queryLong(conn,
                    "SELECT COUNT(*) FROM t_appointment WHERE patient_id = ? AND work_date = ? "
                            + "AND period = ? AND status IN ('BOOKED','VISITED')",
                    patientId, slot.getWorkDate(), slot.getPeriod());
            if (dup > 0) {
                throw new BizException("该就诊人当天" + (slot.getPeriod() == 2 ? "下午" : "上午") + "已有预约，请先取消原预约");
            }

            // 第二道闸：CAS 占号
            int rows = slotDao.takeSlot(conn, slotId, slot.getVersion());
            if (rows == 0) {
                throw new BizException("手慢了，这个号刚被别人约走，请重新选择");
            }

            Appointment a = new Appointment();
            a.setOrderNo(genNo("GH"));
            a.setUserId(userId);
            a.setPatientId(patientId);
            a.setDoctorId(slot.getDoctorId());
            a.setDeptId(slot.getDeptId());
            a.setSlotId(slotId);
            a.setWorkDate(slot.getWorkDate());
            a.setPeriod(slot.getPeriod());
            a.setSeqNo(slot.getSeqNo());
            a.setFee(slot.getFee());
            a.setStatus("BOOKED");
            // 第三道闸：唯一索引 uk_appt_slot，重复插入会抛异常并回滚
            int appointmentId = appointmentDao.insert(conn, a);
            a.setId(appointmentId);

            // 挂号费账单（未缴），患者到窗口缴费后由挂号员确认
            Bill bill = new Bill();
            bill.setBillNo(genNo("SF"));
            bill.setAppointmentId(appointmentId);
            bill.setPatientId(patientId);
            bill.setType("REG");
            bill.setAmount(slot.getFee());
            billDao.insert(conn, bill);

            conn.commit();
            return a;
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            if (String.valueOf(e.getMessage()).contains("uk_appt_slot")
                    || String.valueOf(e.getMessage()).contains("Duplicate")) {
                throw new BizException("这个号刚被占用，请刷新后重试");
            }
            throw new BizException("挂号失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /**
     * 取消预约：退号 + 状态改取消 + 挂号费置退。
     * 规则：只能取消「已预约」且就诊日期还没到的单子（当天不能取消，防止临时爽约）。
     */
    public void cancel(int userId, int appointmentId) {
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            Appointment a = appointmentDao.findById(appointmentId);
            if (a == null) {
                throw new BizException("预约单不存在");
            }
            if (a.getUserId() != userId) {
                throw new BizException("无权操作他人的预约单");
            }
            if (!"BOOKED".equals(a.getStatus())) {
                throw new BizException("当前状态（" + a.getStatusText() + "）不允许取消");
            }
            if (LocalDate.parse(a.getWorkDate()).isBefore(LocalDate.now().plusDays(1))) {
                throw new BizException("就诊当天或已过期不能取消，请到窗口办理");
            }

            // 带旧状态条件：若医生此刻刚好点了接诊，这里会得到 0 行，直接失败
            int rows = appointmentDao.cancel(conn, appointmentId);
            if (rows == 0) {
                throw new BizException("预约状态已变化，请刷新后重试");
            }
            slotDao.releaseSlot(conn, a.getSlotId());
            billDao.refundByAppointment(conn, appointmentId);

            conn.commit();
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("取消失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 患者「我的预约」 */
    public Page<Appointment> myPage(int userId, String status, int pageNo, int pageSize) {
        return appointmentDao.page(userId, null, null, null, status, null, pageNo, pageSize);
    }

    public Appointment findById(int id) {
        Appointment a = appointmentDao.findById(id);
        if (a == null) {
            throw new BizException("预约单不存在");
        }
        return a;
    }

    /**
     * 爽约处理：把「已经过期但仍是已预约」的单子标为爽约。
     * 真实系统用定时任务跑；这里由后台按钮触发，同时用 Listener 启动一个后台线程每天跑一次。
     */
    public int markNoShow() {
        return appointmentDao.markNoShowBefore(LocalDate.now().toString());
    }

    /** 单号生成：前缀 + 秒级时间 + 3 位随机，够用且可读 */
    private String genNo(String prefix) {
        return prefix + LocalDateTime.now().format(NO_FMT) + String.format("%03d", ThreadLocalRandom.current().nextInt(1000));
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
