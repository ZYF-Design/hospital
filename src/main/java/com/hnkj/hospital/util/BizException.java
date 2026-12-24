package com.hnkj.hospital.util;

/**
 * 业务异常：Service 层发现「号源已被抢」「状态不允许取消」这类可预期的失败时抛出，
 * 由 BaseServlet 统一捕获后转成页面提示，不打印堆栈，避免把可预期业务失败当系统错误。
 */
public class BizException extends RuntimeException {

    public BizException(String message) {
        super(message);
    }

    public BizException(String message, Throwable cause) {
        super(message, cause);
    }
}
