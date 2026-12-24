package com.hnkj.hospital.entity;

/**
 * 用户（三类角色共用）：PATIENT 患者 / DOCTOR 医生 / ADMIN 挂号员（管理员）。
 */
public class User {

    private Integer id;
    private String username;
    private String password;
    private String realName;
    private String phone;
    private String idCard;
    private Integer gender;
    private String role;
    private Integer status;
    private String avatar;
    private String createTime;

    public boolean isPatient() {
        return "PATIENT".equals(role);
    }

    public boolean isDoctor() {
        return "DOCTOR".equals(role);
    }

    public boolean isAdmin() {
        return "ADMIN".equals(role);
    }

    /** 页面展示用：角色中文名 */
    public String getRoleText() {
        if (role == null) {
            return "";
        }
        switch (role) {
            case "PATIENT":
                return "患者";
            case "DOCTOR":
                return "医生";
            case "ADMIN":
                return "挂号员";
            default:
                return role;
        }
    }

    public String getGenderText() {
        if (gender == null) {
            return "";
        }
        return gender == 1 ? "男" : (gender == 2 ? "女" : "未知");
    }

    public Integer getId() {
        return id;
    }

    public void setId(Integer id) {
        this.id = id;
    }

    public String getUsername() {
        return username;
    }

    public void setUsername(String username) {
        this.username = username;
    }

    public String getPassword() {
        return password;
    }

    public void setPassword(String password) {
        this.password = password;
    }

    public String getRealName() {
        return realName;
    }

    public void setRealName(String realName) {
        this.realName = realName;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }

    public String getIdCard() {
        return idCard;
    }

    public void setIdCard(String idCard) {
        this.idCard = idCard;
    }

    public Integer getGender() {
        return gender;
    }

    public void setGender(Integer gender) {
        this.gender = gender;
    }

    public String getRole() {
        return role;
    }

    public void setRole(String role) {
        this.role = role;
    }

    public Integer getStatus() {
        return status;
    }

    public void setStatus(Integer status) {
        this.status = status;
    }

    public String getAvatar() {
        return avatar;
    }

    public void setAvatar(String avatar) {
        this.avatar = avatar;
    }

    public String getCreateTime() {
        return createTime;
    }

    public void setCreateTime(String createTime) {
        this.createTime = createTime;
    }
}
