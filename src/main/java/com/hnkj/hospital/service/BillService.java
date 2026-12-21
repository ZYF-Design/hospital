package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.BillDao;
import com.hnkj.hospital.dao.PrescriptionDao;
import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.entity.Prescription;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.DBUtil;
import com.hnkj.hospital.util.Page;

import java.math.BigDecimal;
import java.sql.Connection;
import java.util.Arrays;
import java.util.List;

/**
 * 收费服务（模块⑤「收费」）。
 * <p>
 * 缴费方式改成「患者自助」以后，这个类只剩两条线：
 * 1) 缴费：患者在自己的「我的缴费」里选支付方式（支付宝 / 微信 / 现金）确认支付；
 * 2) 后台：只做查询与统计（挂号员的列表页不再提供「收费」按钮）。
 * <p>
 * 缴费要同时改账单和处方状态，两个表必须在同一事务里，
 * 否则会出现「账单已缴、处方仍是未缴费」的对不上账。
 */
public class BillService {

    /** 患者端可选的支付方式（与 t_bill.pay_way 的取值一致） */
    private static final List<String> PAY_WAYS = Arrays.asList("ALIPAY", "WECHAT", "CASH");

    private final BillDao billDao = new BillDao();
    private final PrescriptionDao prescriptionDao = new PrescriptionDao();

    public Page<Bill> page(Integer payStatus, String type, String keyword, int pageNo, int pageSize) {
        return billDao.page(payStatus, type, keyword, pageNo, pageSize);
    }

    public Page<Bill> pageByUser(int userId, int pageNo, int pageSize) {
        return billDao.pageByUser(userId, pageNo, pageSize);
    }

    public int countUnpaid(int userId) {
        return billDao.countUnpaidByUser(userId);
    }

    /** 取一张「属于当前账号」的账单，不存在或不是自己的都按无权限处理 */
    public Bill getOwned(int billId, int userId) {
        Bill bill = billDao.findById(billId);
        if (bill == null || bill.getUserId() == null || bill.getUserId() != userId) {
            throw new BizException("收费单不存在或不属于当前账号");
        }
        return bill;
    }

    /**
     * 患者自助缴费（核心方法）。
     * 四道校验：支付方式合法 → 账单存在 → 账单属于当前账号（防改 URL 替别人付款）→ 尚未缴/退。
     * 然后在一个事务里：带条件更新账单（pay_status=0 才更新，重复点击不会二次入账）
     * + 处方费同步把处方置为已缴费 + 生成发票号。
     */
    public Bill payByPatient(int billId, int userId, String payWay) {
        if (payWay == null || !PAY_WAYS.contains(payWay)) {
            throw new BizException("请选择支付方式：支付宝 / 微信 / 现金");
        }
        Connection conn = null;
        try {
            conn = DBUtil.getConnection();
            conn.setAutoCommit(false);

            Bill bill = billDao.findById(billId);
            if (bill == null) {
                throw new BizException("收费单不存在");
            }
            if (bill.getUserId() == null || bill.getUserId() != userId) {
                throw new BizException("这不是您的账单，无权支付");
            }
            if (!bill.isUnpaid()) {
                throw new BizException("该单已是「" + bill.getPayStatusText() + "」状态，无需重复支付");
            }

            String invoiceNo = "FP" + System.currentTimeMillis();
            int rows = billDao.pay(conn, billId, payWay, invoiceNo);
            if (rows == 0) {
                throw new BizException("该单刚被支付过，请刷新页面");
            }

            if ("PRESCRIPTION".equals(bill.getType()) && bill.getAppointmentId() != null) {
                Prescription p = prescriptionDao.findByAppointment(bill.getAppointmentId());
                if (p != null) {
                    prescriptionDao.markPaid(conn, p.getId());
                }
            }

            conn.commit();
            bill.setPayStatus(1);
            bill.setPayWay(payWay);
            bill.setInvoiceNo(invoiceNo);
            return bill;
        } catch (BizException e) {
            rollback(conn);
            throw e;
        } catch (Exception e) {
            rollback(conn);
            throw new BizException("缴费失败：" + e.getMessage(), e);
        } finally {
            closeAndRestore(conn);
        }
    }

    public BigDecimal todayIncome() {
        String today = java.time.LocalDate.now().toString();
        return billDao.sumPaid(today, today);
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
