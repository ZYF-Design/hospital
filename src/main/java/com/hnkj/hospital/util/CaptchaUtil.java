package com.hnkj.hospital.util;

import javax.imageio.ImageIO;
import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.io.OutputStream;
import java.security.SecureRandom;

/**
 * 图形验证码：4 位字符 + 干扰线 + 旋转。
 * 验证码文本保存在 Session 中，页面提交后与用户输入比对（不区分大小写），
 * 比对成功立即从 Session 移除，保证「一次一用」，防脚本暴力重放。
 * <p>
 * 去掉了 0/O、1/I/l 这类易混淆字符，减少正常用户输错。
 */
public final class CaptchaUtil {

    private static final String CHARS = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
    private static final SecureRandom RANDOM = new SecureRandom();

    public static final String SESSION_KEY = "captchaCode";

    private CaptchaUtil() {
    }

    public static String randomCode(int length) {
        StringBuilder sb = new StringBuilder(length);
        for (int i = 0; i < length; i++) {
            sb.append(CHARS.charAt(RANDOM.nextInt(CHARS.length())));
        }
        return sb.toString();
    }

    /** 绘制验证码图片，宽 100 高 38，正好放进登录框右侧 */
    public static BufferedImage drawImage(String code) {
        int w = 100;
        int h = 38;
        BufferedImage img = new BufferedImage(w, h, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = img.createGraphics();
        try {
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            g.setColor(new Color(245, 247, 250));
            g.fillRect(0, 0, w, h);

            // 干扰线
            g.setStroke(new BasicStroke(1.2f));
            for (int i = 0; i < 6; i++) {
                g.setColor(randomColor(150, 210));
                g.drawLine(RANDOM.nextInt(w), RANDOM.nextInt(h), RANDOM.nextInt(w), RANDOM.nextInt(h));
            }

            // 字符：逐个轻微旋转、错位，提高机器识别成本
            for (int i = 0; i < code.length(); i++) {
                g.setColor(randomColor(20, 110));
                g.setFont(new Font("Arial", Font.BOLD, 24 + RANDOM.nextInt(3)));
                double theta = (RANDOM.nextDouble() - 0.5) * 0.5;
                int x = 10 + i * 21;
                int y = 27 + RANDOM.nextInt(4);
                g.rotate(theta, x, y);
                g.drawString(String.valueOf(code.charAt(i)), x, y);
                g.rotate(-theta, x, y);
            }

            // 噪点
            for (int i = 0; i < 30; i++) {
                img.setRGB(RANDOM.nextInt(w), RANDOM.nextInt(h), randomColor(120, 200).getRGB());
            }
        } finally {
            g.dispose();
        }
        return img;
    }

    public static void writePng(BufferedImage img, OutputStream out) throws IOException {
        ImageIO.write(img, "png", out);
    }

    private static Color randomColor(int min, int max) {
        int range = max - min;
        return new Color(min + RANDOM.nextInt(range), min + RANDOM.nextInt(range), min + RANDOM.nextInt(range));
    }
}
