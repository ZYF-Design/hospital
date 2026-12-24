<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="就诊人管理"/>
<c:set var="nav" value="patients"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>我的就诊人 <span class="sub">挂号时必须选择一位实名就诊人</span></h3>
    </div>
    <table class="table">
        <thead>
        <tr><th>姓名</th><th>关系</th><th>性别</th><th>年龄</th><th>身份证号（脱敏）</th><th>手机号</th><th>建档时间</th></tr>
        </thead>
        <tbody>
        <c:if test="${empty patients}">
            <tr><td colspan="7" class="table-empty">还没有就诊人，请在下方添加</td></tr>
        </c:if>
        <c:forEach items="${patients}" var="p">
            <tr>
                <td><b>${p.name}</b></td>
                <td><span class="tag tag-gray">${p.relation}</span></td>
                <td>${p.genderText}</td>
                <td class="num">${p.age}</td>
                <td>${p.idCardMask}</td>
                <td>${p.phone}</td>
                <td class="nowrap muted">${p.createTime}</td>
            </tr>
        </c:forEach>
        </tbody>
    </table>
</div>

<div class="card">
    <div class="card-title"><h3>添加就诊人</h3></div>
    <form method="post" action="${ctx}/patient/addPatient" onsubmit="return checkPatient()">
        <div class="form-grid">
            <div class="form-item">
                <label>姓名 <span class="req">*</span></label>
                <input type="text" name="name" id="name" required maxlength="32" placeholder="请输入真实姓名"/>
            </div>
            <div class="form-item">
                <label>身份证号 <span class="req">*</span></label>
                <input type="text" name="idCard" id="idCard" required maxlength="18" placeholder="18 位身份证号"/>
            </div>
            <div class="form-item">
                <label>性别</label>
                <select name="gender">
                    <option value="1">男</option>
                    <option value="2">女</option>
                    <option value="0">未知</option>
                </select>
            </div>
            <div class="form-item">
                <label>出生日期</label>
                <input type="date" name="birth"/>
            </div>
            <div class="form-item">
                <label>手机号</label>
                <input type="tel" name="phone" id="phone" maxlength="11" placeholder="11 位手机号"/>
            </div>
            <div class="form-item">
                <label>与本人关系</label>
                <select name="relation">
                    <option value="本人">本人</option>
                    <option value="家属">家属</option>
                    <option value="子女">子女</option>
                    <option value="父母">父母</option>
                </select>
            </div>
        </div>
        <div class="form-actions">
            <button type="submit" class="btn btn-primary">保存</button>
        </div>
    </form>
</div>

<script>
    function checkPatient() {
        var name = document.getElementById('name').value.trim();
        var idCard = document.getElementById('idCard').value.trim();
        var phone = document.getElementById('phone').value.trim();
        if (!name) { alert('请填写姓名'); return false; }
        if (!/^\d{17}[\dXx]$/.test(idCard)) { alert('身份证号应为 18 位'); return false; }
        if (phone && !/^1[3-9]\d{9}$/.test(phone)) { alert('手机号格式不正确'); return false; }
        return true;
    }
</script>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
