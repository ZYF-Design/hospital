package com.hnkj.hospital.entity;

import java.math.BigDecimal;

/**
 * 预约挂号单（业务主表）。
 * 状态链：BOOKED 已预约 → VISITED 已就诊 → FINISHED 已完成；
 * 岔路：BOOKED → CANCELLED 已取消 / NO_SHOW 爽约。
 * 状态只能按链路前进，由 RegisterService / ClinicService 用带状态条件的 UPDATE 保证。
 */
public class Appointment {

    private Integer id;
    private String orderNo;
    private Integer userId;
    private Integer patientId;
    private Integer doctorId;
    private Integer deptId;
    private Integer slotId;
    private String workDate;
    private Integer period;
    private Integer seqNo;
    private BigDecimal fee;
    private String status;
    private String createTime;
    private String visitTime;
    private String cancelTime;

    /* 联表字段 */
    private String patientName;
    private String patientIdCard;
    private Integer patientGender;
    private String doctorName;
    private String doctorTitle;
    private String deptName;

    public String getPeriodText() { return period != null && period == 2 ? "下午" : "上午"; }

    public String getStatusText() {
        if (status == null) { return ""; }
        switch (status) {
            case "BOOKED": return "已预约";
            case "VISITED": return "已就诊";
            case "FINISHED": return "已完成";
            case "CANCELLED": return "已取消";
            case "NO_SHOW": return "爽约";
            default: return status;
        }
    }

    /** 供 JSP 控制按钮显示：只有「已预约」才能取消或接诊 */
    public boolean isBooked() { return "BOOKED".equals(status); }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public String getOrderNo() { return orderNo; }
    public void setOrderNo(String orderNo) { this.orderNo = orderNo; }
    public Integer getUserId() { return userId; }
    public void setUserId(Integer userId) { this.userId = userId; }
    public Integer getPatientId() { return patientId; }
    public void setPatientId(Integer patientId) { this.patientId = patientId; }
    public Integer getDoctorId() { return doctorId; }
    public void setDoctorId(Integer doctorId) { this.doctorId = doctorId; }
    public Integer getDeptId() { return deptId; }
    public void setDeptId(Integer deptId) { this.deptId = deptId; }
    public Integer getSlotId() { return slotId; }
    public void setSlotId(Integer slotId) { this.slotId = slotId; }
    public String getWorkDate() { return workDate; }
    public void setWorkDate(String workDate) { this.workDate = workDate; }
    public Integer getPeriod() { return period; }
    public void setPeriod(Integer period) { this.period = period; }
    public Integer getSeqNo() { return seqNo; }
    public void setSeqNo(Integer seqNo) { this.seqNo = seqNo; }
    public BigDecimal getFee() { return fee; }
    public void setFee(BigDecimal fee) { this.fee = fee; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getCreateTime() { return createTime; }
    public void setCreateTime(String createTime) { this.createTime = createTime; }
    public String getVisitTime() { return visitTime; }
    public void setVisitTime(String visitTime) { this.visitTime = visitTime; }
    public String getCancelTime() { return cancelTime; }
    public void setCancelTime(String cancelTime) { this.cancelTime = cancelTime; }
    public String getPatientName() { return patientName; }
    public void setPatientName(String patientName) { this.patientName = patientName; }
    public String getPatientIdCard() { return patientIdCard; }
    public void setPatientIdCard(String patientIdCard) { this.patientIdCard = patientIdCard; }
    public Integer getPatientGender() { return patientGender; }
    public void setPatientGender(Integer patientGender) { this.patientGender = patientGender; }
    public String getDoctorName() { return doctorName; }
    public void setDoctorName(String doctorName) { this.doctorName = doctorName; }
    public String getDoctorTitle() { return doctorTitle; }
    public void setDoctorTitle(String doctorTitle) { this.doctorTitle = doctorTitle; }
    public String getDeptName() { return deptName; }
    public void setDeptName(String deptName) { this.deptName = deptName; }
}
