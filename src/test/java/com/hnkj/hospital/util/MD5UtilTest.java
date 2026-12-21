package com.hnkj.hospital.util;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 密码工具单元测试（用例 U-01 ~ U-04）
 */
class MD5UtilTest {

    @Test
    @DisplayName("U-01 加盐后应为 32 位十六进制字符串")
    void encrypt_shouldReturn32Hex() {
        String hash = MD5Util.encrypt("123456", "admin");
        assertEquals(32, hash.length());
        assertTrue(hash.matches("^[0-9a-f]{32}$"));
    }

    @Test
    @DisplayName("U-02 相同密码不同盐（用户名）必须得到不同密文")
    void encrypt_samePasswordDifferentSalt_shouldDiffer() {
        assertNotEquals(MD5Util.encrypt("123456", "admin"), MD5Util.encrypt("123456", "patient1"));
    }

    @Test
    @DisplayName("U-03 与建库脚本中的初始密码一致（admin/123456）")
    void encrypt_shouldMatchSeedData() {
        assertEquals("562a1b5583ae0170d5a78f0bc97b2cbe", MD5Util.encrypt("123456", "admin"));
    }

    @Test
    @DisplayName("U-04 校验密码：正确通过、错误拒绝")
    void matches_shouldVerifyCorrectly() {
        String stored = MD5Util.encrypt("123456", "patient1");
        assertTrue(MD5Util.matches("123456", "patient1", stored));
        assertFalse(MD5Util.matches("1234567", "patient1", stored));
        assertFalse(MD5Util.matches("123456", "patient2", stored));
    }
}
