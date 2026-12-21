<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="${empty doctor.id ? '新增医生' : '编辑医生'}"/>
<c:set var="nav" value="doctor"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>${empty doctor.id ? '新增医生' : '编辑医生'}</h3>
        <a class="btn btn-sm" href="${ctx}/admin/doctor/list">返回列表</a>
    </div>

    <%-- enctype 必须是 multipart/form-data，服务端 @MultipartConfig 才能用 Part 取文件 --%>
    <form method="post" action="${ctx}/admin/doctor/save" enctype="multipart/form-data" onsubmit="return checkDoctor()">
        <input type="hidden" name="id" value="${doctor.id}"/>
        <div class="form-grid">
            <div class="form-item">
                <label>姓名 <span class="req">*</span></label>
                <input type="text" name="name" id="name" value="${doctor.name}" maxlength="32" required/>
            </div>
            <div class="form-item">
                <label>所属科室 <span class="req">*</span></label>
                <select name="deptId" required>
                    <option value="">请选择科室</option>
                    <c:forEach items="${deptFlat}" var="d">
                        <option value="${d.id}" ${doctor.deptId eq d.id ? 'selected' : ''}>
                            <c:if test="${d.parentId ne 0}">　└ </c:if>${d.name}
                        </option>
                    </c:forEach>
                </select>
            </div>
            <div class="form-item">
                <label>职称</label>
                <select name="title">
                    <c:forEach items="主任医师,副主任医师,主治医师,住院医师" var="t">
                        <option value="${t}" ${doctor.title eq t ? 'selected' : ''}>${t}</option>
                    </c:forEach>
                </select>
            </div>
            <div class="form-item">
                <label>挂号费（元）</label>
                <input type="number" name="regFee" value="${empty doctor.regFee ? '10.00' : doctor.regFee}" min="0" step="0.01"/>
            </div>
            <div class="form-item full">
                <label>擅长方向</label>
                <input type="text" name="specialty" value="${doctor.specialty}" maxlength="200"/>
            </div>
            <div class="form-item full">
                <label>医生简介</label>
                <textarea name="intro" maxlength="500">${doctor.intro}</textarea>
            </div>
            <div class="form-item">
                <label>头像（jpg/png/gif，≤2MB）</label>
                <input type="file" name="avatarFile" accept="image/*"/>
                <c:if test="${not empty doctor.avatar}">
                    <div class="mt8">
                        <img src="${ctx}/${doctor.avatar}" alt="当前头像" style="width:72px;height:72px;border-radius:50%;object-fit:cover"/>
                        <div class="hint">当前头像，重新上传将覆盖</div>
                    </div>
                </c:if>
            </div>
            <div class="form-item">
                <label>状态</label>
                <select name="status">
                    <option value="1" ${doctor.status eq 1 or empty doctor.status ? 'selected' : ''}>出诊中</option>
                    <option value="0" ${doctor.status eq 0 ? 'selected' : ''}>停诊</option>
                </select>
            </div>

            <c:if test="${empty doctor.id}">
                <div class="form-item">
                    <label>关联已有账号</label>
                    <select name="userId">
                        <option value="">（不关联，改用下方新建账号）</option>
                        <c:forEach items="${users}" var="u">
                            <option value="${u.id}">${u.username}（${u.realName}）</option>
                        </c:forEach>
                    </select>
                    <div class="hint">只有角色为 DOCTOR 且未绑定医生档案的账号会出现在这里</div>
                </div>
                <div class="form-item">
                    <label>或新建登录账号</label>
                    <input type="text" name="newUsername" maxlength="20" placeholder="如 doctor5"/>
                    <input type="password" name="newPassword" maxlength="20" placeholder="初始密码，默认 123456" class="mt8"/>
                </div>
            </c:if>
        </div>

        <div class="form-actions">
            <button type="submit" class="btn btn-primary">保存</button>
            <a class="btn" href="${ctx}/admin/doctor/list">取消</a>
        </div>
    </form>
</div>

<script>
    function checkDoctor() {
        var name = document.getElementById('name').value.trim();
        if (!name) { alert('请填写医生姓名'); return false; }
        return true;
    }
</script>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
