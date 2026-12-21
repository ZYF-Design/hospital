<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="${empty dept.id ? '新增科室' : '编辑科室'}"/>
<c:set var="nav" value="dept"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>${empty dept.id ? '新增科室' : '编辑科室'}</h3>
        <a class="btn btn-sm" href="${ctx}/admin/dept/list">返回列表</a>
    </div>

    <form method="post" action="${ctx}/admin/dept/save" onsubmit="return checkDept()">
        <input type="hidden" name="id" value="${dept.id}"/>
        <div class="form-grid">
            <div class="form-item">
                <label>科室名称 <span class="req">*</span></label>
                <input type="text" name="name" id="name" value="${dept.name}" maxlength="50" required/>
            </div>
            <div class="form-item">
                <label>上级科室</label>
                <select name="parentId">
                    <option value="0">（无，作为一级科室）</option>
                    <c:forEach items="${deptFlat}" var="d">
                        <c:if test="${d.parentId eq 0 and d.id ne dept.id}">
                            <option value="${d.id}" ${dept.parentId eq d.id ? 'selected' : ''}>${d.name}</option>
                        </c:if>
                    </c:forEach>
                </select>
            </div>
            <div class="form-item">
                <label>科室编码</label>
                <input type="text" name="code" value="${dept.code}" maxlength="20" placeholder="如 NK-HX"/>
            </div>
            <div class="form-item">
                <label>位置</label>
                <input type="text" name="location" value="${dept.location}" maxlength="100" placeholder="如 门诊楼 2 层 201-205"/>
            </div>
            <div class="form-item">
                <label>排序号</label>
                <input type="number" name="sortNo" value="${empty dept.sortNo ? 0 : dept.sortNo}" min="0"/>
            </div>
            <div class="form-item">
                <label>状态</label>
                <select name="status">
                    <option value="1" ${dept.status eq 1 or empty dept.status ? 'selected' : ''}>启用</option>
                    <option value="0" ${dept.status eq 0 ? 'selected' : ''}>停用</option>
                </select>
            </div>
            <div class="form-item full">
                <label>科室简介</label>
                <textarea name="intro" maxlength="500">${dept.intro}</textarea>
            </div>
        </div>
        <div class="form-actions">
            <button type="submit" class="btn btn-primary">保存</button>
            <a class="btn" href="${ctx}/admin/dept/list">取消</a>
        </div>
    </form>
</div>

<script>
    function checkDept() {
        if (!document.getElementById('name').value.trim()) { alert('请填写科室名称'); return false; }
        return true;
    }
</script>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
