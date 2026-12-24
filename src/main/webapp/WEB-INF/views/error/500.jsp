<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="系统错误"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="auth-page">
    <div class="auth-card" style="width:520px">
        <h1 style="color:#dc2626">500 · 系统错误</h1>
        <div class="sub">请把下面的信息反馈给开发人员，并查看 Tomcat 控制台日志</div>
        <div class="alert alert-error mt16">
            ${pageContext.exception['class'].name}
        </div>
        <div class="hint" style="word-break:break-all">
            ${pageContext.exception.message}
        </div>
        <div class="form-actions">
            <a class="btn btn-primary" href="${ctx}/">回首页</a>
            <a class="btn" href="javascript:history.back()">返回上一页</a>
        </div>
    </div>
</div>
</body>
</html>
