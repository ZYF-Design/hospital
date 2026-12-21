package com.hnkj.hospital.filter;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.FilterConfig;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;

import java.io.IOException;

/**
 * 编码过滤器：统一把请求与响应设为 UTF-8。
 * <p>
 * 必须放在过滤器链最前面（web.xml 里 filter-mapping 的先后 = 执行顺序），
 * 否则 AuthFilter 里读中文参数、或 JSP 输出中文时会出现乱码。
 * 只用 setCharacterEncoding 不改 Content-Type，避免把图片/CSS 的响应类型改坏。
 */
public class EncodingFilter implements Filter {

    private String encoding = "UTF-8";

    @Override
    public void init(FilterConfig filterConfig) {
        String e = filterConfig.getInitParameter("encoding");
        if (e != null && !e.isEmpty()) {
            encoding = e;
        }
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        request.setCharacterEncoding(encoding);
        response.setCharacterEncoding(encoding);
        chain.doFilter(request, response);
    }

    @Override
    public void destroy() {
        // 无资源需要释放
    }
}
