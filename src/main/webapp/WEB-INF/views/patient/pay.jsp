<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="支付确认"/>
<c:set var="nav" value="bills"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<div class="card" style="max-width:680px;margin:0 auto">
    <div class="card-title">
        <h3>支付确认 <span class="sub">支付方式由患者自己选择，支付后账单立即变为已缴</span></h3>
        <a class="btn btn-sm" href="${ctx}/patient/bills">返回我的缴费</a>
    </div>

    <div class="alert alert-info">
        ${bill.typeText}
        <c:if test="${not empty bill.deptName}">· ${bill.deptName}</c:if>
        <c:if test="${not empty bill.doctorName}">· ${bill.doctorName}</c:if>
        ｜ 就诊人 ${bill.patientName} ｜ 收费单号 ${bill.billNo}
    </div>

    <div style="text-align:center;padding:6px 0 22px">
        <div class="muted">应付金额</div>
        <div class="amount" style="font-size:38px;margin:4px 0 2px">￥${bill.amount}</div>
    </div>

    <form method="post" action="${ctx}/patient/doPay" onsubmit="return checkPay()">
        <input type="hidden" name="id" value="${bill.id}"/>

        <h3>选择支付方式</h3>
        <div class="pay-way-grid">
            <label class="pay-way on" onclick="pickPay(this)">
                <input type="radio" name="payWay" value="ALIPAY" checked/>支付宝
                <span class="sub">手机扫码支付</span>
            </label>
            <label class="pay-way" onclick="pickPay(this)">
                <input type="radio" name="payWay" value="WECHAT"/>微信支付
                <span class="sub">手机扫码支付</span>
            </label>
            <label class="pay-way" onclick="pickPay(this)">
                <input type="radio" name="payWay" value="CASH"/>现金
                <span class="sub">到院窗口支付</span>
            </label>
        </div>

        <div class="form-actions">
            <button type="submit" class="btn btn-primary btn-lg" id="payBtn">确认支付 ￥${bill.amount}</button>
            <a class="btn btn-lg" href="${ctx}/patient/bills">暂不支付</a>
        </div>
        <div class="hint mt8">
            支付成功后账单状态变为「已缴」并生成发票号；后台「收费管理」里会同步显示你的支付方式、缴费时间和发票号。
        </div>
    </form>
</div>

<script>
    function pickPay(el) {
        var items = document.querySelectorAll('.pay-way');
        for (var i = 0; i < items.length; i++) { items[i].classList.remove('on'); }
        el.classList.add('on');
    }
    function checkPay() {
        if (!document.querySelector('input[name=payWay]:checked')) {
            alert('请选择支付方式');
            return false;
        }
        return confirm('确认支付 ￥${bill.amount} 吗？');
    }
</script>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
