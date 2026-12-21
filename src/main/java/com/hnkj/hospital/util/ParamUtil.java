package com.hnkj.hospital.util;

import jakarta.servlet.http.HttpServletRequest;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;

/**
 * 请求参数工具：把「取值 + 去空格 + 默认值 + 类型转换」收敛到一处，
 * 避免每个 Servlet 里重复写 Integer.parseInt(request.getParameter(...)) 并且到处 try-catch。
 * 转换失败一律抛 BizException，由 BaseServlet 统一转成页面提示，非法数据进不了库。
 */
public final class ParamUtil {

    private ParamUtil() {
    }

    public static String str(HttpServletRequest req, String name) {
        String v = req.getParameter(name);
        return v == null ? null : v.trim();
    }

    public static String str(HttpServletRequest req, String name, String def) {
        String v = str(req, name);
        return (v == null || v.isEmpty()) ? def : v;
    }

    public static int intVal(HttpServletRequest req, String name, int def) {
        String v = str(req, name);
        if (v == null || v.isEmpty()) {
            return def;
        }
        try {
            return Integer.parseInt(v);
        } catch (NumberFormatException e) {
            throw new BizException("参数 " + name + " 必须是数字：" + v);
        }
    }

    public static Integer intObj(HttpServletRequest req, String name) {
        String v = str(req, name);
        if (v == null || v.isEmpty()) {
            return null;
        }
        try {
            return Integer.valueOf(v);
        } catch (NumberFormatException e) {
            throw new BizException("参数 " + name + " 必须是数字：" + v);
        }
    }

    public static LocalDate date(HttpServletRequest req, String name) {
        String v = str(req, name);
        if (v == null || v.isEmpty()) {
            return null;
        }
        try {
            return LocalDate.parse(v);
        } catch (DateTimeParseException e) {
            throw new BizException("日期格式应为 yyyy-MM-dd：" + v);
        }
    }

    public static BigDecimal money(HttpServletRequest req, String name, BigDecimal def) {
        String v = str(req, name);
        if (v == null || v.isEmpty()) {
            return def;
        }
        try {
            return new BigDecimal(v).setScale(2, java.math.RoundingMode.HALF_UP);
        } catch (NumberFormatException e) {
            throw new BizException("金额格式不正确：" + v);
        }
    }
}
