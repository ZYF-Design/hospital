package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.DepartmentDao;
import com.hnkj.hospital.dao.DoctorDao;
import com.hnkj.hospital.entity.Department;
import com.hnkj.hospital.entity.Doctor;
import com.hnkj.hospital.util.BizException;
import com.hnkj.hospital.util.Page;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 基础资料服务：科室树与医生档案（模块①「科室与医生」）。
 */
public class BaseDataService {

    private final DepartmentDao deptDao = new DepartmentDao();
    private final DoctorDao doctorDao = new DoctorDao();

    /* ================= 科室 ================= */

    /**
     * 科室树：数据量小，一次查全表在内存里按 parentId 分组，
     * 比递归查库（每条科室一次 SQL）快且不会出现 N+1。
     */
    public List<Department> deptTree(boolean onlyEnabled) {
        List<Department> all = onlyEnabled ? deptDao.findEnabled() : deptDao.findAll();
        Map<Integer, Integer> doctorCounts = deptDao.countDoctorGroup();

        Map<Integer, Department> index = new LinkedHashMap<>();
        for (Department d : all) {
            d.setDoctorCount(doctorCounts.getOrDefault(d.getId(), 0));
            index.put(d.getId(), d);
        }
        List<Department> roots = new ArrayList<>();
        for (Department d : all) {
            if (d.isTop()) {
                roots.add(d);
            } else {
                Department parent = index.get(d.getParentId());
                if (parent != null) {
                    parent.getChildren().add(d);
                    // 一级科室的医生数含子科室，患者端点一级科室也能看到医生
                    parent.setDoctorCount(parent.getDoctorCount() + d.getDoctorCount());
                } else {
                    roots.add(d); // 父科室被停用时，子科室提升为根，避免数据「消失」
                }
            }
        }
        return roots;
    }

    public List<Department> deptFlat() {
        return deptDao.findAll();
    }

    public Department findDept(int id) {
        Department d = deptDao.findById(id);
        if (d == null) {
            throw new BizException("科室不存在");
        }
        return d;
    }

    public void saveDept(Department d) {
        if (d.getName() == null || d.getName().trim().isEmpty()) {
            throw new BizException("科室名称不能为空");
        }
        if (d.getName().length() > 50) {
            throw new BizException("科室名称不能超过 50 个字符");
        }
        if (d.getParentId() != null && d.getParentId() == (d.getId() == null ? -1 : d.getId())) {
            throw new BizException("上级科室不能选自己");
        }
        if (d.getId() == null) {
            deptDao.insert(d);
        } else {
            deptDao.updateDept(d);
        }
    }

    /** 删除科室前先查引用：有子科室或有医生都不许删，防止产生孤儿数据 */
    public void deleteDept(int id) {
        if (deptDao.countChildren(id) > 0) {
            throw new BizException("该科室下还有子科室，请先删除子科室");
        }
        if (deptDao.countDoctors(id) > 0) {
            throw new BizException("该科室下还有医生，不能删除");
        }
        if (deptDao.countSchedules(id) > 0) {
            throw new BizException("该科室下还有排班或预约记录，不能删除");
        }
        deptDao.deleteById(id);
    }

    /* ================= 医生 ================= */

    public Page<Doctor> doctorPage(Integer deptId, String keyword, Integer status, int pageNo, int pageSize) {
        return doctorDao.page(deptId, keyword, status, pageNo, pageSize);
    }

    /**
     * 某科室的出诊医生。若该科室是「一级科室」（下挂二级科室），
     * 则把子科室的医生一并返回 —— 患者点「内科」不该看到空白页。
     */
    public List<Doctor> doctorsOfDept(int deptId) {
        List<Integer> ids = new ArrayList<>();
        ids.add(deptId);
        for (Department d : deptDao.findAll()) {
            if (d.getParentId() != null && d.getParentId() == deptId) {
                ids.add(d.getId());
            }
        }
        if (ids.size() == 1) {
            return doctorDao.listByDept(deptId);
        }
        return doctorDao.listByDeptIds(ids);
    }

    public Doctor findDoctor(int id) {
        Doctor d = doctorDao.findById(id);
        if (d == null) {
            throw new BizException("医生不存在");
        }
        return d;
    }

    public Doctor findDoctorByUser(int userId) {
        return doctorDao.findByUserId(userId);
    }

    public void saveDoctor(Doctor d) {
        if (d.getName() == null || d.getName().trim().isEmpty()) {
            throw new BizException("医生姓名不能为空");
        }
        if (d.getDeptId() == null || d.getDeptId() <= 0) {
            throw new BizException("请选择所属科室");
        }
        if (d.getRegFee() == null || d.getRegFee().compareTo(BigDecimal.ZERO) < 0) {
            throw new BizException("挂号费不能为负数");
        }
        if (d.getId() == null) {
            if (d.getUserId() == null || d.getUserId() <= 0) {
                throw new BizException("请为医生指定登录账号");
            }
            doctorDao.insert(d);
        } else {
            doctorDao.updateDoctor(d);
        }
    }

    public void updateDoctorAvatar(int doctorId, String avatar) {
        doctorDao.updateAvatar(doctorId, avatar);
    }

    public void deleteDoctor(int id) {
        if (doctorDao.countSchedules(id) > 0) {
            throw new BizException("该医生已有排班记录，请先停诊而不是删除");
        }
        doctorDao.deleteById(id);
    }
}
