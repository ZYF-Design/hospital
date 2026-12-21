package com.hnkj.hospital.entity;

import java.math.BigDecimal;

/**
 * 医生：与登录账号一对一（userId），归属一个科室。
 */
public class Doctor {

    private Integer id;
    private Integer userId;
    private Integer deptId;
    private String name;
    private String title;
    private String specialty;
    private String intro;
    private String avatar;
    private BigDecimal regFee;
    private Integer status;

    /** 联表带出，便于列表展示 */
    private String deptName;
    private String username;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getUserId() { return userId; }
    public void setUserId(Integer userId) { this.userId = userId; }
    public Integer getDeptId() { return deptId; }
    public void setDeptId(Integer deptId) { this.deptId = deptId; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getTitle() { return title; }
    public void setTitle(String title) { this.title = title; }
    public String getSpecialty() { return specialty; }
    public void setSpecialty(String specialty) { this.specialty = specialty; }
    public String getIntro() { return intro; }
    public void setIntro(String intro) { this.intro = intro; }
    public String getAvatar() { return avatar; }
    public void setAvatar(String avatar) { this.avatar = avatar; }
    public BigDecimal getRegFee() { return regFee; }
    public void setRegFee(BigDecimal regFee) { this.regFee = regFee; }
    public Integer getStatus() { return status; }
    public void setStatus(Integer status) { this.status = status; }
    public String getDeptName() { return deptName; }
    public void setDeptName(String deptName) { this.deptName = deptName; }
    public String getUsername() { return username; }
    public void setUsername(String username) { this.username = username; }
}
