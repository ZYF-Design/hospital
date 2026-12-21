package com.hnkj.hospital.entity;

import java.math.BigDecimal;

/**
 * 号源：一条记录 = 一个可预约的「号」。
 * status：0 可用 / 1 已预约 / 2 已就诊 / 3 停诊
 * version：乐观锁版本号，扣号时参与 UPDATE 条件，配合 status 构成 CAS。
 */
public class Slot {

    private Integer id;
    private Integer scheduleId;
    private Integer doctorId;
    private Integer deptId;
    private String workDate;
    private Integer period;
    private Integer seqNo;
    private BigDecimal fee;
    private Integer status;
    private Integer version;

    public String getStatusText() {
        if (status == null) { return ""; }
        switch (status) {
            case 0: return "可预约";
            case 1: return "已预约";
            case 2: return "已就诊";
            case 3: return "停诊";
            default: return String.valueOf(status);
        }
    }

    public boolean isAvailable() { return status != null && status == 0; }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getScheduleId() { return scheduleId; }
    public void setScheduleId(Integer scheduleId) { this.scheduleId = scheduleId; }
    public Integer getDoctorId() { return doctorId; }
    public void setDoctorId(Integer doctorId) { this.doctorId = doctorId; }
    public Integer getDeptId() { return deptId; }
    public void setDeptId(Integer deptId) { this.deptId = deptId; }
    public String getWorkDate() { return workDate; }
    public void setWorkDate(String workDate) { this.workDate = workDate; }
    public Integer getPeriod() { return period; }
    public void setPeriod(Integer period) { this.period = period; }
    public Integer getSeqNo() { return seqNo; }
    public void setSeqNo(Integer seqNo) { this.seqNo = seqNo; }
    public BigDecimal getFee() { return fee; }
    public void setFee(BigDecimal fee) { this.fee = fee; }
    public Integer getStatus() { return status; }
    public void setStatus(Integer status) { this.status = status; }
    public Integer getVersion() { return version; }
    public void setVersion(Integer version) { this.version = version; }
}
