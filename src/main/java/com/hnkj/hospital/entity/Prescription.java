package com.hnkj.hospital.entity;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.List;

/**
 * 处方主表：一次就诊一张处方，金额由明细汇总而来（不是手填）。
 */
public class Prescription {

    private Integer id;
    private Integer recordId;
    private Integer appointmentId;
    private Integer patientId;
    private Integer doctorId;
    private BigDecimal totalAmount;
    private Integer status;   // 0未缴费 1已缴费
    private String createTime;

    private List<PrescriptionItem> items = new ArrayList<>();
    private String patientName;

    public String getStatusText() { return status != null && status == 1 ? "已缴费" : "未缴费"; }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getRecordId() { return recordId; }
    public void setRecordId(Integer recordId) { this.recordId = recordId; }
    public Integer getAppointmentId() { return appointmentId; }
    public void setAppointmentId(Integer appointmentId) { this.appointmentId = appointmentId; }
    public Integer getPatientId() { return patientId; }
    public void setPatientId(Integer patientId) { this.patientId = patientId; }
    public Integer getDoctorId() { return doctorId; }
    public void setDoctorId(Integer doctorId) { this.doctorId = doctorId; }
    public BigDecimal getTotalAmount() { return totalAmount; }
    public void setTotalAmount(BigDecimal totalAmount) { this.totalAmount = totalAmount; }
    public Integer getStatus() { return status; }
    public void setStatus(Integer status) { this.status = status; }
    public String getCreateTime() { return createTime; }
    public void setCreateTime(String createTime) { this.createTime = createTime; }
    public List<PrescriptionItem> getItems() { return items; }
    public void setItems(List<PrescriptionItem> items) { this.items = items == null ? new ArrayList<>() : items; }
    public String getPatientName() { return patientName; }
    public void setPatientName(String patientName) { this.patientName = patientName; }
}
