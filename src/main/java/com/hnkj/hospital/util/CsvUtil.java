package com.hnkj.hospital.util;

import jakarta.servlet.http.HttpServletResponse;

import java.io.IOException;
import java.io.OutputStream;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;

/**
 * CSV 导出工具（基础能力 6：统计与导出）。
 * <p>
 * 两个要点：
 * 1) 开头写 UTF-8 BOM（EF BB BF），否则 Excel 打开中文全是乱码——答辩现场最容易翻车的点；
 * 2) 字段里含逗号、双引号、换行时用双引号包裹，内部双引号写成两个，符合 RFC4180。
 */
public final class CsvUtil {

    private CsvUtil() {
    }

    public static String escape(String value) {
        if (value == null) {
            return "";
        }
        boolean needQuote = value.contains(",") || value.contains("\"") || value.contains("\n") || value.contains("\r");
        String v = value.replace("\"", "\"\"");
        return needQuote ? "\"" + v + "\"" : v;
    }

    public static String joinRow(List<String> cells) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < cells.size(); i++) {
            if (i > 0) {
                sb.append(',');
            }
            sb.append(escape(cells.get(i)));
        }
        return sb.append("\r\n").toString();
    }

    /** 直接把 CSV 内容写进响应，浏览器弹下载 */
    public static void writeResponse(HttpServletResponse resp, String fileName, String content) throws IOException {
        resp.reset();
        resp.setContentType("text/csv;charset=UTF-8");
        String encoded = URLEncoder.encode(fileName, StandardCharsets.UTF_8).replace("+", "%20");
        resp.setHeader("Content-Disposition",
                "attachment; filename=\"" + encoded + "\"; filename*=UTF-8''" + encoded);
        try (OutputStream out = resp.getOutputStream()) {
            out.write(0xEF);
            out.write(0xBB);
            out.write(0xBF);
            out.write(content.getBytes(StandardCharsets.UTF_8));
            out.flush();
        }
    }
}
