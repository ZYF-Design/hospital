<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="页面不存在"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="auth-page">
    <div class="auth-card">
        <h1>404 · 页面不存在</h1>
        <div class="sub">请求的地址没有对应的处理程序</div>
        <div class="form-actions">
            <a class="btn btn-primary" href="${ctx}/">回首页</a>
        </div>
    </div>
</div>
</body>
</html>
