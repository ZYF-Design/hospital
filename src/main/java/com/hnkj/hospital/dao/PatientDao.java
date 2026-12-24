package com.hnkj.hospital.dao;

import com.hnkj.hospital.entity.Patient;

import java.util.List;

/**
 * 就诊人 DAO。
 */
public class PatientDao extends BaseDao {

    private static final RowMapper<Patient> MAPPER = rs -> {
        Patient p = new Patient();
        p.setId(rs.getInt("id"));
        p.setUserId(rs.getInt("user_id"));
        p.setName(rs.getString("name"));
        p.setIdCard(rs.getString("id_card"));
        p.setGender(rs.getInt("gender"));
        p.setBirth(dateStr(rs, "birth"));
        p.setPhone(rs.getString("phone"));
        p.setRelation(rs.getString("relation"));
        p.setCreateTime(timeStr(rs, "create_time"));
        return p;
    };

    public List<Patient> findByUser(int userId) {
        return queryList("SELECT * FROM t_patient WHERE user_id = ? ORDER BY id", MAPPER, userId);
    }

    public Patient findById(int id) {
        return queryOne("SELECT * FROM t_patient WHERE id = ?", MAPPER, id);
    }

    public boolean existsIdCard(int userId, String idCard) {
        return queryLong("SELECT COUNT(*) FROM t_patient WHERE user_id = ? AND id_card = ?", userId, idCard) > 0;
    }

    public int insert(Patient p) {
        return insertReturnKey(
                "INSERT INTO t_patient (user_id, name, id_card, gender, birth, phone, relation) "
                        + "VALUES (?, ?, ?, ?, ?, ?, ?)",
                p.getUserId(), p.getName(), p.getIdCard(), p.getGender(), p.getBirth(),
                p.getPhone(), p.getRelation());
    }

    public int countByUser(int userId) {
        return (int) queryLong("SELECT COUNT(*) FROM t_patient WHERE user_id = ?", userId);
    }
}
