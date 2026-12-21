package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.util.Page;

import java.sql.Connection;
import java.util.ArrayList;
import java.util.List;

/**
 * 收费单 DAO。
 * <p>
 * 两个查询视角共用同一段 BASE_SELECT：
 * · 后台「收费管理」看全部账单（按缴费状态/类型/关键字筛选）；
 * · 患者端「我的缴费」只查「就诊人归属当前账号」的账单（p.user_id = ?）。
 */
public class BillDao extends BaseDao {

    private static final String BASE_SELECT =
            "SELECT b.*, p.name AS patient_name, p.user_id AS owner_user_id, a.order_no, "
                    + "d.name AS doctor_name, dp.name AS dept_name "
                    + "FROM t_bill b "
                    + "JOIN t_patient p ON p.id = b.patient_id "
                    + "LEFT JOIN t_appointment a ON a.id = b.appointment_id "
                    + "LEFT JOIN t_doctor d ON d.id = a.doctor_id "
                    + "LEFT JOIN t_department dp ON dp.id = a.dept_id ";

    private static final RowMapper<Bill> MAPPER = rs -> {
        Bill b = new Bill();
        b.setId(rs.getInt("id"));
        b.setBillNo(rs.getString("bill_no"));
        b.setAppointmentId((Integer) rs.getObject("appointment_id"));
        b.setPatientId(rs.getInt("patient_id"));
        b.setType(rs.getString("type"));
        b.setAmount(rs.getBigDecimal("amount"));
        b.setPayStatus(rs.getInt("pay_status"));
        b.setPayWay(rs.getString("pay_way"));
        b.setPayTime(timeStr(rs, "pay_time"));
        b.setInvoiceNo(rs.getString("invoice_no"));
        b.setCreateTime(timeStr(rs, "create_time"));
        b.setPatientName(rs.getString("patient_name"));
        b.setOrderNo(rs.getString("order_no"));
        b.setUserId((Integer) rs.getObject("owner_user_id"));
        b.setDoctorName(rs.getString("doctor_name"));
        b.setDeptName(rs.getString("dept_name"));
        return b;
    };

    public int insert(Connection conn, Bill b) {
        return insertReturnKey(conn,
                "INSERT INTO t_bill (bill_no, appointment_id, patient_id, type, amount, pay_status) "
                        + "VALUES (?, ?, ?, ?, ?, 0)",
                b.getBillNo(), b.getAppointmentId(), b.getPatientId(), b.getType(), b.getAmount());
    }

    public Bill findById(int id) {
        return queryOne(BASE_SELECT + "WHERE b.id = ?", MAPPER, id);
    }

    public Bill findByAppointment(int appointmentId, String type) {
        return queryOne(BASE_SELECT + "WHERE b.appointment_id = ? AND b.type = ?", MAPPER, appointmentId, type);
    }

    /** 后台收费列表：缴费状态 + 类型 + 关键字（单号/姓名）组合分页 */
    public Page<Bill> page(Integer payStatus, String type, String keyword, int pageNo, int pageSize) {
        StringBuilder where = new StringBuilder(" WHERE 1 = 1 ");
        List<Object> params = new ArrayList<>();
        if (payStatus != null) {
            where.append(" AND b.pay_status = ? ");
            params.add(payStatus);
        }
        if (type != null && !type.isEmpty()) {
            where.append(" AND b.type = ? ");
            params.add(type);
        }
        if (keyword != null && !keyword.isEmpty()) {
            where.append(" AND (b.bill_no LIKE ? OR p.name LIKE ?) ");
            params.add("%" + keyword + "%");
            params.add("%" + keyword + "%");
        }

        Page<Bill> page = new Page<>(pageNo, pageSize);
        page.setTotal(queryLong("SELECT COUNT(*) FROM t_bill b JOIN t_patient p ON p.id = b.patient_id " + where,
                params.toArray()));

        params.add(page.getPageSize());
        params.add(page.getOffset());
        page.setList(queryList(BASE_SELECT + where + " ORDER BY b.pay_status, b.id DESC LIMIT ? OFFSET ?",
                MAPPER, params.toArray()));
        return page;
    }

    /** 患者端「我的缴费」：只列当前账号下就诊人的账单，未缴排前面 */
    public Page<Bill> pageByUser(int userId, int pageNo, int pageSize) {
        Page<Bill> page = new Page<>(pageNo, pageSize);
        page.setTotal(queryLong("SELECT COUNT(*) FROM t_bill b JOIN t_patient p ON p.id = b.patient_id "
                + "WHERE p.user_id = ?", userId));
        page.setList(queryList(BASE_SELECT + "WHERE p.user_id = ? ORDER BY b.pay_status, b.id DESC LIMIT ? OFFSET ?",
                MAPPER, userId, page.getPageSize(), page.getOffset()));
        return page;
    }

    /** 当前账号下待缴账单笔数（用于「我的预约」顶部提醒） */
    public int countUnpaidByUser(int userId) {
        return (int) queryLong("SELECT COUNT(*) FROM t_bill b JOIN t_patient p ON p.id = b.patient_id "
                + "WHERE p.user_id = ? AND b.pay_status = 0", userId);
    }

    /** 缴费：带 pay_status 条件，重复点「支付」不会重复入账 */
    public int pay(Connection conn, int billId, String payWay, String invoiceNo) {
        return update(conn, "UPDATE t_bill SET pay_status = 1, pay_way = ?, pay_time = NOW(), invoice_no = ? "
                + "WHERE id = ? AND pay_status = 0", payWay, invoiceNo, billId);
    }

    /** 未缴费时按最新处方总额调整金额 */
    public int updateAmount(Connection conn, int billId, java.math.BigDecimal amount) {
        return update(conn, "UPDATE t_bill SET amount = ? WHERE id = ? AND pay_status = 0", amount, billId);
    }

    /** 取消预约时把挂账单置为已退 */
    public int refundByAppointment(Connection conn, int appointmentId) {
        return update(conn, "UPDATE t_bill SET pay_status = 2 WHERE appointment_id = ? AND type = 'REG' AND pay_status IN (0, 1)",
                appointmentId);
    }

    /** 已缴金额合计（用于统计看板） */
    public java.math.BigDecimal sumPaid(String dateFrom, String dateTo) {
        return queryOne("SELECT IFNULL(SUM(amount), 0) AS s FROM t_bill WHERE pay_status = 1 "
                        + "AND DATE(pay_time) BETWEEN ? AND ?",
                rs -> rs.getBigDecimal("s"), dateFrom, dateTo);
    }
}
