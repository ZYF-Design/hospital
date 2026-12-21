package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.PatientDao;
import com.hnkj.hospital.entity.Patient;
import com.hnkj.hospital.util.BizException;

import java.time.LocalDate;
import java.util.List;

/**
 * 就诊人服务：实名档案维护。
 * 挂号时必须校验「这个就诊人属于当前登录账号」，否则 A 用户能拿 B 的档案去挂号。
 */
public class PatientService {

    private final PatientDao patientDao = new PatientDao();

    public List<Patient> listByUser(int userId) {
        return patientDao.findByUser(userId);
    }

    public Patient findOwned(int patientId, int userId) {
        Patient p = patientDao.findById(patientId);
        if (p == null || p.getUserId() != userId) {
            throw new BizException("就诊人不存在或不属于当前账号");
        }
        return p;
    }

    public void add(Patient p) {
        if (p.getName() == null || p.getName().trim().isEmpty() || p.getName().length() > 32) {
            throw new BizException("就诊人姓名不能为空且不超过 32 字");
        }
        if (p.getIdCard() == null || !p.getIdCard().matches("^\\d{17}[\\dXx]$")) {
            throw new BizException("身份证号应为 18 位");
        }
        if (p.getPhone() != null && !p.getPhone().isEmpty() && !p.getPhone().matches("^1[3-9]\\d{9}$")) {
            throw new BizException("手机号格式不正确");
        }
        if (p.getBirth() != null && !p.getBirth().trim().isEmpty()) {
            try {
                LocalDate birth = LocalDate.parse(p.getBirth().trim());
                if (birth.isAfter(LocalDate.now())) {
                    throw new BizException("出生日期不能晚于今天");
                }
                p.setBirth(birth.toString());
            } catch (java.time.format.DateTimeParseException e) {
                throw new BizException("出生日期格式不正确，应为 yyyy-MM-dd");
            }
        } else {
            // 关键：表单没填出生日期时收到的是空串 ""，而 birth 列是 DATE。
            // MySQL 8 严格模式下插入 '' 会直接报 Incorrect date value，必须转成 null
            p.setBirth(null);
        }
        if (patientDao.existsIdCard(p.getUserId(), p.getIdCard())) {
            throw new BizException("该身份证号已在本账号下建档");
        }
        patientDao.insert(p);
    }
}
