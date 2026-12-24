package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.MedicalRecord;

import java.sql.Connection;
import java.util.List;

/**
 * 接诊记录 DAO。
 */
public class RecordDao extends BaseDao {

    private static final String BASE_SELECT =
            "SELECT r.*, p.name AS patient_name, d.name AS doctor_name, a.order_no, a.work_date "
                    + "FROM t_medical_record r "
                    + "JOIN t_patient p ON p.id = r.patient_id "
                    + "JOIN t_doctor d ON d.id = r.doctor_id "
                    + "JOIN t_appointment a ON a.id = r.appointment_id ";

    private static final RowMapper<MedicalRecord> MAPPER = rs -> {
        MedicalRecord r = new MedicalRecord();
        r.setId(rs.getInt("id"));
        r.setAppointmentId(rs.getInt("appointment_id"));
        r.setPatientId(rs.getInt("patient_id"));
        r.setDoctorId(rs.getInt("doctor_id"));
        r.setChief(rs.getString("chief"));
        r.setDiagnosis(rs.getString("diagnosis"));
        r.setAdvice(rs.getString("advice"));
        r.setCreateTime(timeStr(rs, "create_time"));
        r.setPatientName(rs.getString("patient_name"));
        r.setDoctorName(rs.getString("doctor_name"));
        r.setOrderNo(rs.getString("order_no"));
        r.setWorkDate(dateStr(rs, "work_date"));
        return r;
    };

    public int insert(Connection conn, MedicalRecord r) {
        return insertReturnKey(conn,
                "INSERT INTO t_medical_record (appointment_id, patient_id, doctor_id, chief, diagnosis, advice) "
                        + "VALUES (?, ?, ?, ?, ?, ?)",
                r.getAppointmentId(), r.getPatientId(), r.getDoctorId(),
                r.getChief(), r.getDiagnosis(), r.getAdvice());
    }

    /** 一个预约单一条记录，用于接诊页回显（有则改、无则建） */
    public MedicalRecord findByAppointment(int appointmentId) {
        return queryOne(BASE_SELECT + "WHERE r.appointment_id = ?", MAPPER, appointmentId);
    }

    public MedicalRecord findById(int id) {
        return queryOne(BASE_SELECT + "WHERE r.id = ?", MAPPER, id);
    }

    /** 患者历史就诊记录 */
    public List<MedicalRecord> listByPatient(int patientId) {
        return queryList(BASE_SELECT + "WHERE r.patient_id = ? ORDER BY r.id DESC", MAPPER, patientId);
    }

    public int updateRecord(MedicalRecord r) {
        return update("UPDATE t_medical_record SET chief = ?, diagnosis = ?, advice = ? WHERE id = ?",
                r.getChief(), r.getDiagnosis(), r.getAdvice(), r.getId());
    }

    public int updateRecord(Connection conn, MedicalRecord r) {
        return update(conn, "UPDATE t_medical_record SET chief = ?, diagnosis = ?, advice = ? WHERE id = ?",
                r.getChief(), r.getDiagnosis(), r.getAdvice(), r.getId());
    }
}
