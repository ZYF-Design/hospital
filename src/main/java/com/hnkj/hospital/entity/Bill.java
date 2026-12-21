package com.hnkj.hospital.entity;

import java.math.BigDecimal;

/**
 * 收费单：挂号费（REG）与处方费（PRESCRIPTION）统一在这里缴费、开发票。
 * 挂号时自动生成一张未缴的 REG 单，患者到窗口缴费后由挂号员置为已缴。
 */
public class Bill {

    private Integer id;
    private String billNo;
    private Integer appointmentId;
    private Integer patientId;
    private String type;
    private BigDecimal amount;
    private Integer payStatus;   // 0未缴 1已缴 2已退
    private String payWay;       // CASH / ALIPAY / WECHAT
    private String payTime;
    private String invoiceNo;
    private String createTime;

    private String patientName;
    private String orderNo;
    private Integer userId;       // 账单所属账号（就诊人的所属账号），患者缴费时做归属校验
    private String deptName;      // 挂号科室，患者端展示用
    private String doctorName;    // 挂号医生

    public String getTypeText() { return "PRESCRIPTION".equals(type) ? "处方费" : "挂号费"; }

    public String getPayStatusText() {
        if (payStatus == null) { return ""; }
        switch (payStatus) {
            case 0: return "未缴";
            case 1: return "已缴";
            case 2: return "已退";
            default: return String.valueOf(payStatus);
        }
    }

    public String getPayWayText() {
        if (payWay == null) { return "-"; }
        switch (payWay) {
            case "CASH": return "现金";
            case "ALIPAY": return "支付宝";
            case "WECHAT": return "微信";
            default: return payWay;
        }
    }

    public boolean isUnpaid() { return payStatus != null && payStatus == 0; }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public String getBillNo() { return billNo; }
    public void setBillNo(String billNo) { this.billNo = billNo; }
    public Integer getAppointmentId() { return appointmentId; }
    public void setAppointmentId(Integer appointmentId) { this.appointmentId = appointmentId; }
    public Integer getPatientId() { return patientId; }
    public void setPatientId(Integer patientId) { this.patientId = patientId; }
    public String getType() { return type; }
    public void setType(String type) { this.type = type; }
    public BigDecimal getAmount() { return amount; }
    public void setAmount(BigDecimal amount) { this.amount = amount; }
    public Integer getPayStatus() { return payStatus; }
    public void setPayStatus(Integer payStatus) { this.payStatus = payStatus; }
    public String getPayWay() { return payWay; }
    public void setPayWay(String payWay) { this.payWay = payWay; }
    public String getPayTime() { return payTime; }
    public void setPayTime(String payTime) { this.payTime = payTime; }
    public String getInvoiceNo() { return invoiceNo; }
    public void setInvoiceNo(String invoiceNo) { this.invoiceNo = invoiceNo; }
    public String getCreateTime() { return createTime; }
    public void setCreateTime(String createTime) { this.createTime = createTime; }
    public String getPatientName() { return patientName; }
    public void setPatientName(String patientName) { this.patientName = patientName; }
    public String getOrderNo() { return orderNo; }
    public void setOrderNo(String orderNo) { this.orderNo = orderNo; }
    public Integer getUserId() { return userId; }
    public void setUserId(Integer userId) { this.userId = userId; }
    public String getDeptName() { return deptName; }
    public void setDeptName(String deptName) { this.deptName = deptName; }
    public String getDoctorName() { return doctorName; }
    public void setDoctorName(String doctorName) { this.doctorName = doctorName; }
}
