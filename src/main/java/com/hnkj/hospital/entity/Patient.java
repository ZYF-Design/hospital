package com.hnkj.hospital.entity;

import java.time.LocalDate;
import java.time.Period;

/**
 * 就诊人：实名档案，与登录账号分离。一个账号可绑定多个就诊人（本人、父母、子女），
 * 这是真实医院系统的通行做法——账号是「操作人」，就诊人是「看病的对象」。
 */
public class Patient {

    private Integer id;
    private Integer userId;
    private String name;
    private String idCard;
    private Integer gender;
    private String birth;
    private String phone;
    private String relation;
    private String createTime;

    public String getGenderText() {
        if (gender == null) { return ""; }
        return gender == 1 ? "男" : (gender == 2 ? "女" : "未知");
    }

    /** 由出生日期算年龄，用于医生接诊时判断人群 */
    public int getAge() {
        if (birth == null || birth.isEmpty()) { return 0; }
        try {
            return Period.between(LocalDate.parse(birth), LocalDate.now()).getYears();
        } catch (Exception e) {
            return 0;
        }
    }

    /** 身份证脱敏：保留前 6 后 4，中间打星 */
    public String getIdCardMask() {
        if (idCard == null || idCard.length() < 10) { return idCard; }
        return idCard.substring(0, 6) + "********" + idCard.substring(idCard.length() - 4);
    }

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getUserId() { return userId; }
    public void setUserId(Integer userId) { this.userId = userId; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getIdCard() { return idCard; }
    public void setIdCard(String idCard) { this.idCard = idCard; }
    public Integer getGender() { return gender; }
    public void setGender(Integer gender) { this.gender = gender; }
    public String getBirth() { return birth; }
    public void setBirth(String birth) { this.birth = birth; }
    public String getPhone() { return phone; }
    public void setPhone(String phone) { this.phone = phone; }
    public String getRelation() { return relation; }
    public void setRelation(String relation) { this.relation = relation; }
    public String getCreateTime() { return createTime; }
    public void setCreateTime(String createTime) { this.createTime = createTime; }
}
