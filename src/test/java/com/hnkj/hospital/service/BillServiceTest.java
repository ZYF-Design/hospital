package com.hnkj.hospital.service;

import com.hnkj.hospital.entity.Bill;
import com.hnkj.hospital.util.BizException;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/**
 * 患者自助缴费的校验单元测试（用例 U-18 ~ U-20）。
 * 支付方式校验发生在拿数据库连接之前，所以不连库也能跑。
 */
class BillServiceTest {

    private final BillService service = new BillService();

    @Test
    @DisplayName("U-18 支付方式为 null 或空串要被拒绝（前端没选或参数被篡改）")
    void payByPatient_nullWay() {
        assertThrows(BizException.class, () -> service.payByPatient(1, 1, null));
        assertThrows(BizException.class, () -> service.payByPatient(1, 1, ""));
    }

    @Test
    @DisplayName("U-19 非白名单支付方式要被拒绝（只认 ALIPAY / WECHAT / CASH，且区分大小写）")
    void payByPatient_invalidWay() {
        assertThrows(BizException.class, () -> service.payByPatient(1, 1, "BITCOIN"));
        assertThrows(BizException.class, () -> service.payByPatient(1, 1, "alipay"));
        assertThrows(BizException.class, () -> service.payByPatient(1, 1, "UNIONPAY"));
    }

    @Test
    @DisplayName("U-20 三种合法支付方式的中文文案映射正确，未支付时显示 -")
    void bill_payWayText() {
        Bill b = new Bill();
        assertEquals("-", b.getPayWayText());

        b.setPayWay("ALIPAY");
        assertEquals("支付宝", b.getPayWayText());
        b.setPayWay("WECHAT");
        assertEquals("微信", b.getPayWayText());
        b.setPayWay("CASH");
        assertEquals("现金", b.getPayWayText());
    }
}
