<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="操作失败"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="auth-page">
    <div class="auth-card" style="width:460px">
        <h1 style="color:#d97706">操作未完成</h1>
        <div class="alert alert-error mt16">${errorMsg}</div>
        <div class="hint">这是一次可预期的业务失败（例如号源已被抢、状态不允许操作），系统已回滚本次事务，数据未发生变化。</div>
        <div class="form-actions">
            <a class="btn btn-primary" href="javascript:history.back()">返回上一页</a>
            <a class="btn" href="${ctx}/">回首页</a>
        </div>
    </div>
</div>
</body>
</html>
