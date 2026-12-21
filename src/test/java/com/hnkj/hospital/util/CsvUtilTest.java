package com.hnkj.hospital.util;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.Arrays;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * CSV 导出工具单元测试（用例 U-05 ~ U-07）
 */
class CsvUtilTest {

    @Test
    @DisplayName("U-05 普通字段原样输出，行以 CRLF 结束")
    void joinRow_normal() {
        String row = CsvUtil.joinRow(Arrays.asList("GH001", "2026-12-14", "已预约"));
        assertEquals("GH001,2026-12-14,已预约\r\n", row);
    }

    @Test
    @DisplayName("U-06 含逗号、引号的字段必须用双引号包裹，内部引号写成两个")
    void joinRow_escapeSpecialChars() {
        assertEquals("\"张三,李四\"", CsvUtil.escape("张三,李四"));
        assertEquals("\"他说\"\"好\"\"\"", CsvUtil.escape("他说\"好\""));
        assertEquals("", CsvUtil.escape(null));
        assertEquals("正常文本", CsvUtil.escape("正常文本"));
    }

    @Test
    @DisplayName("U-07 含换行的字段也要包裹，否则会串行")
    void escape_newline() {
        String v = CsvUtil.escape("第一行\n第二行");
        assertTrue(v.startsWith("\"") && v.endsWith("\""));
    }
}
