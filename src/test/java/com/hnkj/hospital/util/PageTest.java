package com.hnkj.hospital.util;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.Arrays;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 分页工具单元测试（用例 U-10 ~ U-12）
 */
class PageTest {

    @Test
    @DisplayName("U-10 总页数按向上取整计算，余数不足一页也算一页")
    void totalPages_shouldCeil() {
        Page<String> p = new Page<>(1, 10);
        p.setTotal(0);
        assertEquals(0, p.getTotalPages());
        p.setTotal(1);
        assertEquals(1, p.getTotalPages());
        p.setTotal(21);
        assertEquals(3, p.getTotalPages());
    }

    @Test
    @DisplayName("U-11 LIMIT 偏移量 = (页码-1) × 每页条数")
    void offset_shouldBeCalculated() {
        Page<String> p = new Page<>(3, 10);
        assertEquals(20, p.getOffset());
        p.setPageNo(1);
        assertEquals(0, p.getOffset());
    }

    @Test
    @DisplayName("U-12 非法页码与条数要兜底，不能拼出负数 LIMIT")
    void invalidInput_shouldFallback() {
        Page<String> p = new Page<>(-5, 0);
        assertEquals(1, p.getPageNo());
        assertEquals(10, p.getPageSize());
        assertFalse(p.isHasPrev());
        p.setTotal(100);
        assertTrue(p.isHasNext());
        p.setList(Arrays.asList("a"));
        assertFalse(p.isEmpty());
    }
}
