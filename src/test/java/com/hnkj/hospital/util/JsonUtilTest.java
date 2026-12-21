package com.hnkj.hospital.util;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;

/**
 * JSON 工具单元测试（用例 U-08 ~ U-09）——校验 ECharts 数据接口的输出格式
 */
class JsonUtilTest {

    @Test
    @DisplayName("U-08 折线图数据结构序列化正确")
    void toJson_trendStruct() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("axis", Arrays.asList("12-08", "12-09"));
        m.put("value", Arrays.asList(3, 5));
        assertEquals("{\"axis\":[\"12-08\",\"12-09\"],\"value\":[3,5]}", JsonUtil.toJson(m));
    }

    @Test
    @DisplayName("U-09 字符串中的引号与反斜杠必须转义，避免破坏 JSON")
    void toJson_escapeString() {
        assertEquals("\"a\\\"b\"", JsonUtil.quote("a\"b"));
        assertEquals("\"a\\\\b\"", JsonUtil.quote("a\\b"));
        assertEquals("null", JsonUtil.quote(null));
    }
}
