package com.hnkj.hospital.service;

import com.hnkj.hospital.util.BizException;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * 注册校验单元测试（用例 U-13 ~ U-17）。
 * 这些用例都在「打开数据库连接之前」抛出 BizException，
 * 因此不需要真实数据库即可执行，适合作为持续集成里的快速回归。
 */
class UserServiceValidationTest {

    private final UserService service = new UserService();

    @Test
    @DisplayName("U-13 账号必须以字母开头，纯数字/以数字开头要被拒绝")
    void register_invalidUsername() {
        BizException e = assertThrows(BizException.class,
                () -> service.register("123abc", "123456", "123456", "张三", "13900000001", null, 1));
        assertEquals("账号需以字母开头，4—20 位字母、数字或下划线", e.getMessage());

        assertThrows(BizException.class,
                () -> service.register("ab", "123456", "123456", "张三", "13900000001", null, 1));
    }

    @Test
    @DisplayName("U-14 密码长度 6—20 位")
    void register_invalidPasswordLength() {
        assertThrows(BizException.class,
                () -> service.register("patient9", "12345", "12345", "张三", null, null, 1));
        assertThrows(BizException.class,
                () -> service.register("patient9", "123456789012345678901", "123456789012345678901", "张三", null, null, 1));
    }

    @Test
    @DisplayName("U-15 两次密码必须一致")
    void register_passwordNotMatch() {
        BizException e = assertThrows(BizException.class,
                () -> service.register("patient9", "123456", "654321", "张三", null, null, 1));
        assertEquals("两次输入的密码不一致", e.getMessage());
    }

    @Test
    @DisplayName("U-16 手机号与身份证号格式校验，非法数据不入库")
    void register_invalidPhoneAndIdCard() {
        assertThrows(BizException.class,
                () -> service.register("patient9", "123456", "123456", "张三", "12345", null, 1));
        assertThrows(BizException.class,
                () -> service.register("patient9", "123456", "123456", "张三", "13900000001", "1234567890", 1));
    }

    @Test
    @DisplayName("U-17 姓名不能为空")
    void register_emptyRealName() {
        assertThrows(BizException.class,
                () -> service.register("patient9", "123456", "123456", "", null, null, 1));
    }
}
