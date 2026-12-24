package com.hnkj.hospital.entity;

/**
 * 接诊记录：医生点「接诊」后生成，一个预约单一条（数据库 uk_record_appt 保证）。
 * 主诉、诊断、医嘱三个字段是病历的最小集合。
 */
public class MedicalRecord {

    private Integer id;
    private Integer appointmentId;
    private Integer patientId;
    private Integer doctorId;
    private String chief;
    private String diagnosis;
    private String advice;
    private String createTime;

    /* 联表字段 */
    private String patientName;
    private String doctorName;
    private String orderNo;
    private String workDate;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getAppointmentId() { return appointmentId; }
    public void setAppointmentId(Integer appointmentId) { this.appointmentId = appointmentId; }
    public Integer getPatientId() { return patientId; }
    public void setPatientId(Integer patientId) { this.patientId = patientId; }
    public Integer getDoctorId() { return doctorId; }
    public void setDoctorId(Integer doctorId) { this.doctorId = doctorId; }
    public String getChief() { return chief; }
    public void setChief(String chief) { this.chief = chief; }
    public String getDiagnosis() { return diagnosis; }
    public void setDiagnosis(String diagnosis) { this.diagnosis = diagnosis; }
    public String getAdvice() { return advice; }
    public void setAdvice(String advice) { this.advice = advice; }
    public String getCreateTime() { return createTime; }
    public void setCreateTime(String createTime) { this.createTime = createTime; }
    public String getPatientName() { return patientName; }
    public void setPatientName(String patientName) { this.patientName = patientName; }
    public String getDoctorName() { return doctorName; }
    public void setDoctorName(String doctorName) { this.doctorName = doctorName; }
    public String getOrderNo() { return orderNo; }
    public void setOrderNo(String orderNo) { this.orderNo = orderNo; }
    public String getWorkDate() { return workDate; }
    public void setWorkDate(String workDate) { this.workDate = workDate; }
}
