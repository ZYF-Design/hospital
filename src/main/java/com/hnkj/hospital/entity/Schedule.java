package com.hnkj.hospital.entity;

import java.math.BigDecimal;

/**
 * 排班（出诊安排）：一个医生某天的上午班或下午班。
 * workDate 用 ISO 字符串 "yyyy-MM-dd" 保存——既能在页面上直接显示，
 * 又能用 compareTo 比较先后，还能直接作为 SQL 参数绑定。
 */
public class Schedule {

    private Integer id;
    private Integer doctorId;
    private Integer deptId;
    private String workDate;
    private Integer period;      // 1上午 2下午
    private Integer maxNum;
    private BigDecimal fee;
    private Integer status;      // 1正常 0停诊

    private String doctorName;
    private String deptName;
    private int bookedCount;     // 已占用号源数
    private int slotCount;       // 已生成号源数
    private int availableCount;  // 剩余可用号源数（患者端展示用）

    public String getPeriodText() { return period != null && period == 2 ? "下午" : "上午"; }

    /** 剩余可约号数 */
    public int getRemainCount() { return Math.max(0, maxNum == null ? 0 : maxNum - bookedCount); }

    /** 号源是否已生成（生成过的班次不允许改号源总数，避免与已发号冲突） */
    public boolean isGenerated() { return slotCount > 0; }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getDoctorId() { return doctorId; }
    public void setDoctorId(Integer doctorId) { this.doctorId = doctorId; }
    public Integer getDeptId() { return deptId; }
    public void setDeptId(Integer deptId) { this.deptId = deptId; }
    public String getWorkDate() { return workDate; }
    public void setWorkDate(String workDate) { this.workDate = workDate; }
    public Integer getPeriod() { return period; }
    public void setPeriod(Integer period) { this.period = period; }
    public Integer getMaxNum() { return maxNum; }
    public void setMaxNum(Integer maxNum) { this.maxNum = maxNum; }
    public BigDecimal getFee() { return fee; }
    public void setFee(BigDecimal fee) { this.fee = fee; }
    public Integer getStatus() { return status; }
    public void setStatus(Integer status) { this.status = status; }
    public String getDoctorName() { return doctorName; }
    public void setDoctorName(String doctorName) { this.doctorName = doctorName; }
    public String getDeptName() { return deptName; }
    public void setDeptName(String deptName) { this.deptName = deptName; }
    public int getBookedCount() { return bookedCount; }
    public void setBookedCount(int bookedCount) { this.bookedCount = bookedCount; }
    public int getSlotCount() { return slotCount; }
    public void setSlotCount(int slotCount) { this.slotCount = slotCount; }
    public int getAvailableCount() { return availableCount; }
    public void setAvailableCount(int availableCount) { this.availableCount = availableCount; }
}
