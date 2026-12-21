<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="登录"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="auth-page">
    <div class="auth-card">
        <h1>门诊预约挂号系统</h1>
        <div class="sub">仁和医院 · 患者 / 医生 / 挂号员统一入口</div>

        <c:if test="${not empty error}">
            <div class="alert alert-error">${error}</div>
        </c:if>
        <c:if test="${not empty sessionScope.flashMsg}">
            <div class="alert alert-success">${sessionScope.flashMsg}</div>
            <c:remove var="flashMsg" scope="session"/>
        </c:if>

        <form method="post" action="${ctx}/auth/doLogin" onsubmit="return checkLogin()">
            <input type="hidden" name="redirect" value="${param.redirect}"/>
            <div class="form-item">
                <label>账号</label>
                <input type="text" name="username" id="username" value="${username}" placeholder="请输入账号" required maxlength="20"/>
            </div>
            <div class="form-item">
                <label>密码</label>
                <input type="password" name="password" id="password" placeholder="请输入密码" required maxlength="20"/>
            </div>
            <div class="form-item">
                <label>验证码</label>
                <div class="captcha-row">
                    <input type="text" name="captcha" id="captcha" placeholder="4 位验证码" required maxlength="4" autocomplete="off"/>
                    <img id="captchaImg" src="${ctx}/auth/captcha" alt="验证码" title="看不清？点击刷新"
                         onclick="this.src='${ctx}/auth/captcha?t=' + new Date().getTime()"/>
                </div>
            </div>
            <button type="submit" class="btn btn-primary btn-block btn-lg mt8">登 录</button>
        </form>

        <c:url var="regUrl" value="/auth/register"><c:param name="redirect" value="${param.redirect}"/></c:url>
        <div class="auth-foot">
            还没有账号？<a href="${regUrl}">立即注册</a>
        </div>
        <div class="auth-foot" style="margin-top:6px">
            <a href="${ctx}/patient/depts">← 不登录，先看看科室</a>
        </div>
        <div class="auth-foot muted" style="font-size:12px;margin-top:10px">
            演示账号：patient1 / zhaoyi / admin ，密码均为 123456
        </div>
    </div>
</div>
<script>
    function checkLogin() {
        var u = document.getElementById('username').value.trim();
        var p = document.getElementById('password').value;
        var c = document.getElementById('captcha').value.trim();
        if (!u || !p) { alert('请输入账号和密码'); return false; }
        if (c.length !== 4) { alert('请输入 4 位验证码'); return false; }
        return true;
    }
</script>
</body>
</html>
