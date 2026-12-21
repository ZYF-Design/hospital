<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="无权访问"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="auth-page">
    <div class="auth-card">
        <h1 style="color:#dc2626">403 · 无权访问</h1>
        <div class="alert alert-error mt16">
            ${empty message ? '当前账号没有访问该页面的权限。' : message}
        </div>
        <div class="hint">
            权限由 AuthFilter 在入口统一拦截：<br/>
            患者只能访问 /patient/*，医生访问 /doctor/*，挂号员（管理员）访问 /admin/*。
        </div>
        <div class="form-actions">
            <a class="btn btn-primary" href="${ctx}/">回首页</a>
            <a class="btn" href="${ctx}/auth/logout">换个账号登录</a>
        </div>
    </div>
</div>
</body>
</html>
