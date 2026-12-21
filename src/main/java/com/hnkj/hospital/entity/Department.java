package com.hnkj.hospital.entity;

import java.util.ArrayList;
import java.util.List;

/**
 * 科室：parentId = 0 为一级科室，其余挂在父科室下，构成「一级—二级」树。
 * children 与 doctorCount 由 Service 组装，供患者端科室卡片与后台树形表格使用。
 */
public class Department {

    private Integer id;
    private Integer parentId;
    private String name;
    private String code;
    private String location;
    private String intro;
    private Integer sortNo;
    private Integer status;
    private List<Department> children = new ArrayList<>();
    private int doctorCount;

    public boolean isTop() { return parentId == null || parentId == 0; }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getParentId() { return parentId; }
    public void setParentId(Integer parentId) { this.parentId = parentId; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getCode() { return code; }
    public void setCode(String code) { this.code = code; }
    public String getLocation() { return location; }
    public void setLocation(String location) { this.location = location; }
    public String getIntro() { return intro; }
    public void setIntro(String intro) { this.intro = intro; }
    public Integer getSortNo() { return sortNo; }
    public void setSortNo(Integer sortNo) { this.sortNo = sortNo; }
    public Integer getStatus() { return status; }
    public void setStatus(Integer status) { this.status = status; }
    public List<Department> getChildren() { return children; }
    public void setChildren(List<Department> children) { this.children = children == null ? new ArrayList<>() : children; }
    public int getDoctorCount() { return doctorCount; }
    public void setDoctorCount(int doctorCount) { this.doctorCount = doctorCount; }
    public boolean isHasChildren() { return children != null && !children.isEmpty(); }
}
