package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.AppointmentDao;
import com.hnkj.hospital.dao.BillDao;
import com.hnkj.hospital.dao.PrescriptionDao;
import com.hnkj.hospital.dao.RecordDao;
import com.hnkj.hospital.dao.SlotDao;
import com.hnkj.hospital.entity.Appointment;
import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.entity.MedicalRecord;
import com.hnkj.hospital.entity.Prescription;
import com.hnkj.hospital.entity.PrescriptionItem;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.DBUtil;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.sql.Connection;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/**
 * 门诊接诊服务（模块④「就诊与处方」）。
 * <p>
 * 状态流转：BOOKED →（接诊）→ VISITED →（完成）→ FINISHED。
 * 每一步都用「带旧状态条件的 UPDATE」推进，杜绝重复接诊、取消后又被接诊。
 */
public class ClinicService {

    private final AppointmentDao appointmentDao = new AppointmentDao();
    private final RecordDao recordDao = new RecordDao();
    private final PrescriptionDao prescriptionDao = new PrescriptionDao();
    private final SlotDao slotDao = new SlotDao();
    private final BillDao billDao = new BillDao();

    /** 医生工作台：某天的候诊列表 */
    public List<Appointment> listByDate(int doctorId, String workDate, String status) {
        String date = (workDate == null || workDate.isEmpty()) ? LocalDate.now().toString() : workDate;
        return appointmentDao.listByDoctorAndDate(doctorId, date, status);
    }

    /**
     * 接诊：推进状态 + 号源置已就诊 + 建一条空病历（后续可反复编辑）。
     * 三件事同一事务，避免「状态变了但病历没建出来」。
     */
    public MedicalRecord visit(int doctorId, int appointmentId) {
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            Appointment a = appointmentDao.findById(appointmentId);
            checkDoctor(a, doctorId);
            if (!"BOOKED".equals(a.getStatus())) {
                throw new BizException("该患者当前状态为「" + a.getStatusText() + "」，不能接诊");
            }

            int rows = appointmentDao.markVisited(conn, appointmentId);
            if (rows == 0) {
                throw new BizException("该预约刚被患者取消，接诊失败");
            }
            slotDao.markVisited(conn, a.getSlotId());

            MedicalRecord record = recordDao.findByAppointment(appointmentId);
            if (record == null) {
                MedicalRecord nr = new MedicalRecord();
                nr.setAppointmentId(appointmentId);
                nr.setPatientId(a.getPatientId());
                nr.setDoctorId(doctorId);
                nr.setChief("");
                nr.setDiagnosis("");
                nr.setAdvice("");
                int id = recordDao.insert(conn, nr);
                nr.setId(id);
                record = nr;
            }

            conn.commit();
            record.setPatientName(a.getPatientName());
            record.setOrderNo(a.getOrderNo());
            return record;
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("接诊失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 进入接诊页时读取（不改变状态） */
    public MedicalRecord loadRecord(int doctorId, int appointmentId) {
        Appointment a = appointmentDao.findById(appointmentId);
        checkDoctor(a, doctorId);
        MedicalRecord r = recordDao.findByAppointment(appointmentId);
        if (r == null) {
            r = new MedicalRecord();
            r.setAppointmentId(appointmentId);
            r.setPatientId(a.getPatientId());
            r.setDoctorId(doctorId);
            r.setPatientName(a.getPatientName());
            r.setOrderNo(a.getOrderNo());
        }
        return r;
    }

    /**
     * 保存病历与处方（主从表 + 账单同步，一个事务）。
     * 前端传来的价格不作为依据，金额一律由「数量 × 单价」在服务端算。
     */
    public BigDecimal saveRecord(int doctorId, int appointmentId, String chief, String diagnosis, String advice,
                                 String[] drugNames, String[] specs, String[] quantities,
                                 String[] prices, String[] usages) {
        if (chief != null && chief.length() > 500) {
            throw new BizException("主诉不能超过 500 字");
        }
        if (diagnosis == null || diagnosis.trim().isEmpty()) {
            throw new BizException("诊断结论不能为空");
        }

        // 先把明细整理成对象并在内存里校验，避免写了一半才发现数据不对
        List<PrescriptionItem> items = new ArrayList<>();
        BigDecimal total = BigDecimal.ZERO;
        if (drugNames != null) {
            for (int i = 0; i < drugNames.length; i++) {
                String name = drugNames[i] == null ? "" : drugNames[i].trim();
                if (name.isEmpty()) {
                    continue;
                }
                int qty = parseInt(quantities, i, 1);
                BigDecimal price = parseMoney(prices, i);
                if (qty <= 0 || qty > 999) {
                    throw new BizException("药品「" + name + "」数量需在 1—999 之间");
                }
                if (price.compareTo(BigDecimal.ZERO) < 0) {
                    throw new BizException("药品「" + name + "」单价不能为负");
                }
                PrescriptionItem it = new PrescriptionItem();
                it.setDrugName(name.length() > 100 ? name.substring(0, 100) : name);
                it.setSpec(str(specs, i));
                it.setQuantity(qty);
                it.setUnitPrice(price);
                it.setAmount(price.multiply(new BigDecimal(qty)).setScale(2, RoundingMode.HALF_UP));
                it.setUsageDesc(str(usages, i));
                items.add(it);
                total = total.add(it.getAmount());
            }
        }

        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            Appointment a = appointmentDao.findById(appointmentId);
            checkDoctor(a, doctorId);
            if (!"VISITED".equals(a.getStatus()) && !"FINISHED".equals(a.getStatus())) {
                throw new BizException("请先点「接诊」，再写病历与处方");
            }

            MedicalRecord record = recordDao.findByAppointment(appointmentId);
            if (record == null) {
                record = new MedicalRecord();
                record.setAppointmentId(appointmentId);
                record.setPatientId(a.getPatientId());
                record.setDoctorId(doctorId);
                record.setChief(chief);
                record.setDiagnosis(diagnosis);
                record.setAdvice(advice);
                record.setId(recordDao.insert(conn, record));
            } else {
                record.setChief(chief);
                record.setDiagnosis(diagnosis);
                record.setAdvice(advice);
                recordDao.updateRecord(conn, record);
            }

            // 处方：有则改（先删明细再插），无则建
            Prescription p = prescriptionDao.findByAppointment(appointmentId);
            if (p == null) {
                p = new Prescription();
                p.setRecordId(record.getId());
                p.setAppointmentId(appointmentId);
                p.setPatientId(a.getPatientId());
                p.setDoctorId(doctorId);
                p.setTotalAmount(total);
                p.setId(prescriptionDao.insertMain(conn, p));
            } else {
                prescriptionDao.deleteItems(conn, p.getId());
                prescriptionDao.updateTotal(conn, p.getId(), total);
            }
            for (PrescriptionItem it : items) {
                it.setPrescriptionId(p.getId());
                prescriptionDao.insertItem(conn, it);
            }

            // 账单同步：处方费单按最新总额更新，没有就新建
            Bill bill = billDao.findByAppointment(appointmentId, "PRESCRIPTION");
            if (bill == null) {
                if (total.compareTo(BigDecimal.ZERO) > 0) {
                    Bill nb = new Bill();
                    nb.setBillNo("SF" + System.currentTimeMillis());
                    nb.setAppointmentId(appointmentId);
                    nb.setPatientId(a.getPatientId());
                    nb.setType("PRESCRIPTION");
                    nb.setAmount(total);
                    billDao.insert(conn, nb);
                }
            } else if (bill.isUnpaid()) {
                billDao.updateAmount(conn, bill.getId(), total);
            }

            conn.commit();
            return total;
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("保存病历失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    /** 完成就诊：VISITED → FINISHED */
    public void finish(int doctorId, int appointmentId) {
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);
            Appointment a = appointmentDao.findById(appointmentId);
            checkDoctor(a, doctorId);
            int rows = appointmentDao.finish(conn, appointmentId);
            if (rows == 0) {
                throw new BizException("只有「已就诊」的单子可以标记完成");
            }
            conn.commit();
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("操作失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    public Prescription findPrescription(int appointmentId) {
        Prescription p = prescriptionDao.findByAppointment(appointmentId);
        if (p != null) {
            p.setItems(prescriptionDao.listItems(p.getId()));
        }
        return p;
    }

    private void checkDoctor(Appointment a, int doctorId) {
        if (a == null) {
            throw new BizException("预约单不存在");
        }
        if (a.getDoctorId() != doctorId) {
            throw new BizException("这不是您的号，无权操作");
        }
    }

    private static int parseInt(String[] arr, int i, int def) {
        if (arr == null || i >= arr.length || arr[i] == null || arr[i].trim().isEmpty()) {
            return def;
        }
        try {
            return Integer.parseInt(arr[i].trim());
        } catch (NumberFormatException e) {
            throw new BizException("数量必须是整数");
        }
    }

    private static BigDecimal parseMoney(String[] arr, int i) {
        if (arr == null || i >= arr.length || arr[i] == null || arr[i].trim().isEmpty()) {
            return BigDecimal.ZERO;
        }
        try {
            return new BigDecimal(arr[i].trim()).setScale(2, RoundingMode.HALF_UP);
        } catch (NumberFormatException e) {
            throw new BizException("单价必须是数字");
        }
    }

    private static String str(String[] arr, int i) {
        return (arr == null || i >= arr.length || arr[i] == null) ? "" : arr[i].trim();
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
