package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Prescription;
import com.hnkj.hospital.entity.PrescriptionItem;

import java.sql.Connection;
import java.util.List;

/**
 * 处方主从表 DAO。主表一次、明细 N 条，写的时候必须在同一个事务里，
 * 否则会出现「有处方没明细」的半截数据。
 */
public class PrescriptionDao extends BaseDao {

    private static final RowMapper<Prescription> PMAP = rs -> {
        Prescription p = new Prescription();
        p.setId(rs.getInt("id"));
        p.setRecordId(rs.getInt("record_id"));
        p.setAppointmentId(rs.getInt("appointment_id"));
        p.setPatientId(rs.getInt("patient_id"));
        p.setDoctorId(rs.getInt("doctor_id"));
        p.setTotalAmount(rs.getBigDecimal("total_amount"));
        p.setStatus(rs.getInt("status"));
        p.setCreateTime(timeStr(rs, "create_time"));
        return p;
    };

    private static final RowMapper<PrescriptionItem> IMAP = rs -> {
        PrescriptionItem i = new PrescriptionItem();
        i.setId(rs.getInt("id"));
        i.setPrescriptionId(rs.getInt("prescription_id"));
        i.setDrugName(rs.getString("drug_name"));
        i.setSpec(rs.getString("spec"));
        i.setQuantity(rs.getInt("quantity"));
        i.setUnitPrice(rs.getBigDecimal("unit_price"));
        i.setAmount(rs.getBigDecimal("amount"));
        i.setUsageDesc(rs.getString("usage_desc"));
        return i;
    };

    public int insertMain(Connection conn, Prescription p) {
        return insertReturnKey(conn,
                "INSERT INTO t_prescription (record_id, appointment_id, patient_id, doctor_id, total_amount, status) "
                        + "VALUES (?, ?, ?, ?, ?, 0)",
                p.getRecordId(), p.getAppointmentId(), p.getPatientId(), p.getDoctorId(), p.getTotalAmount());
    }

    public void insertItem(Connection conn, PrescriptionItem item) {
        update(conn, "INSERT INTO t_prescription_item (prescription_id, drug_name, spec, quantity, unit_price, amount, usage_desc) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?)",
                item.getPrescriptionId(), item.getDrugName(), item.getSpec(), item.getQuantity(),
                item.getUnitPrice(), item.getAmount(), item.getUsageDesc());
    }

    public int deleteItems(Connection conn, int prescriptionId) {
        return update(conn, "DELETE FROM t_prescription_item WHERE prescription_id = ?", prescriptionId);
    }

    public int updateTotal(Connection conn, int prescriptionId, java.math.BigDecimal total) {
        return update(conn, "UPDATE t_prescription SET total_amount = ? WHERE id = ?", total, prescriptionId);
    }

    public Prescription findByAppointment(int appointmentId) {
        return queryOne("SELECT * FROM t_prescription WHERE appointment_id = ?", PMAP, appointmentId);
    }

    public List<PrescriptionItem> listItems(int prescriptionId) {
        return queryList("SELECT * FROM t_prescription_item WHERE prescription_id = ? ORDER BY id", IMAP, prescriptionId);
    }

    public int markPaid(Connection conn, int prescriptionId) {
        return update(conn, "UPDATE t_prescription SET status = 1 WHERE id = ? AND status = 0", prescriptionId);
    }

    /** 患者端：我的处方（含明细） */
    public List<Prescription> listByPatient(int patientId) {
        List<Prescription> list = queryList("SELECT * FROM t_prescription WHERE patient_id = ? ORDER BY id DESC", PMAP, patientId);
        for (Prescription p : list) {
            p.setItems(listItems(p.getId()));
        }
        return list;
    }
}
