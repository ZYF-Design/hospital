package com.hnkj.hospital.util;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

/**
 * 密码工具：MD5(明文 + ":" + 用户名) 加盐后取 32 位十六进制。
 * <p>
 * 为什么加盐：纯 MD5 对相同密码给出相同结果，彩虹表一查就破；
 * 把用户名作为盐，至少让「同密码不同账号」得到不同密文，
 * 且库里的数据被拖走后无法用现成字典批量还原。
 * （真实生产应使用 BCrypt/PBKDF2 这类慢哈希，课程实训用加盐 MD5 说明原理即可。）
 */
public final class MD5Util {

    private MD5Util() {
    }

    public static String encrypt(String rawPassword, String username) {
        if (rawPassword == null) {
            rawPassword = "";
        }
        String text = rawPassword + ":" + (username == null ? "" : username);
        try {
            MessageDigest md = MessageDigest.getInstance("MD5");
            byte[] bytes = md.digest(text.getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(32);
            for (byte b : bytes) {
                String hex = Integer.toHexString(b & 0xFF);
                if (hex.length() == 1) {
                    sb.append('0');
                }
                sb.append(hex);
            }
            return sb.toString();
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("JDK 不支持 MD5", e);
        }
    }

    public static boolean matches(String rawPassword, String username, String storedHash) {
        return encrypt(rawPassword, username).equalsIgnoreCase(storedHash);
    }
}
