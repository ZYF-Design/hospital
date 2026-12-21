<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="注册"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="auth-page">
    <div class="auth-card" style="width:460px">
        <h1>患者注册</h1>
        <div class="sub">注册后即可在线预约挂号（医生与挂号员账号由管理员开通）</div>

        <c:if test="${not empty error}">
            <div class="alert alert-error">${error}</div>
        </c:if>

        <form method="post" action="${ctx}/auth/doRegister" onsubmit="return checkReg()">
            <input type="hidden" name="redirect" value="${param.redirect}"/>
            <div class="form-item">
                <label>账号 <span class="req">*</span></label>
                <input type="text" name="username" id="username" placeholder="字母开头，4—20 位" required maxlength="20"/>
            </div>
            <div class="form-item">
                <label>密码 <span class="req">*</span></label>
                <input type="password" name="password" id="password" placeholder="6—20 位" required maxlength="20"/>
            </div>
            <div class="form-item">
                <label>确认密码 <span class="req">*</span></label>
                <input type="password" name="confirmPassword" id="confirmPassword" placeholder="再输入一次" required maxlength="20"/>
            </div>
            <div class="form-item">
                <label>真实姓名 <span class="req">*</span></label>
                <input type="text" name="realName" id="realName" placeholder="与身份证一致" required maxlength="32"/>
            </div>
            <div class="form-item">
                <label>手机号</label>
                <input type="tel" name="phone" id="phone" placeholder="11 位手机号" maxlength="11"/>
            </div>
            <div class="form-item">
                <label>身份证号</label>
                <input type="text" name="idCard" id="idCard" placeholder="18 位，用于实名就诊" maxlength="18"/>
                <div class="hint">填写后将自动建档为「本人」就诊人</div>
            </div>
            <div class="form-item">
                <label>性别</label>
                <select name="gender">
                    <option value="1">男</option>
                    <option value="2">女</option>
                    <option value="0">不填</option>
                </select>
            </div>
            <button type="submit" class="btn btn-primary btn-block btn-lg mt16">注 册</button>
        </form>
        <div class="auth-foot">已有账号？<a href="${ctx}/auth/login">返回登录</a></div>
        <div class="auth-foot" style="margin-top:6px"><a href="${ctx}/patient/depts">← 先看看科室</a></div>
    </div>
</div>
<script>
    function checkReg() {
        var u = document.getElementById('username').value.trim();
        var p = document.getElementById('password').value;
        var p2 = document.getElementById('confirmPassword').value;
        var phone = document.getElementById('phone').value.trim();
        var idCard = document.getElementById('idCard').value.trim();

        if (!/^[a-zA-Z][a-zA-Z0-9_]{3,19}$/.test(u)) { alert('账号需以字母开头，4—20 位字母、数字或下划线'); return false; }
        if (p.length < 6 || p.length > 20) { alert('密码长度需为 6—20 位'); return false; }
        if (p !== p2) { alert('两次输入的密码不一致'); return false; }
        if (phone && !/^1[3-9]\d{9}$/.test(phone)) { alert('手机号格式不正确'); return false; }
        if (idCard && !/^\d{17}[\dXx]$/.test(idCard)) { alert('身份证号应为 18 位'); return false; }
        return true;
    }
</script>
</body>
</html>
