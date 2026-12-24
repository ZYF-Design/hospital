<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="新增排班"/>
<c:set var="nav" value="schedule"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>新增排班 <span class="sub">保存后立即按号源数生成号，无需再点一次</span></h3>
        <a class="btn btn-sm" href="${ctx}/admin/schedule/list">返回列表</a>
    </div>

    <form method="post" action="${ctx}/admin/schedule/save" onsubmit="return checkSchedule()">
        <div class="form-grid">
            <div class="form-item">
                <label>医生 <span class="req">*</span></label>
                <select name="doctorId" id="doctorId" required>
                    <option value="">请选择医生</option>
                    <c:forEach items="${doctors}" var="d">
                        <option value="${d.id}">${d.name}（${d.deptName} / ${d.title}）</option>
                    </c:forEach>
                </select>
            </div>
            <div class="form-item">
                <label>出诊日期 <span class="req">*</span></label>
                <input type="date" name="workDate" id="workDate" required/>
                <div class="hint">只能排今天起 30 天内的班</div>
            </div>
            <div class="form-item">
                <label>时段</label>
                <select name="period">
                    <option value="1">上午</option>
                    <option value="2">下午</option>
                </select>
            </div>
            <div class="form-item">
                <label>号源数</label>
                <input type="number" name="maxNum" id="maxNum" value="15" min="1" max="50"/>
                <div class="hint">1—50 个；同一医生同一天同一时段不能重复排班（数据库唯一索引兜底）</div>
            </div>
        </div>
        <div class="form-actions">
            <button type="submit" class="btn btn-primary">保存并生成号源</button>
            <a class="btn" href="${ctx}/admin/schedule/list">取消</a>
        </div>
    </form>
</div>

<script>
    function checkSchedule() {
        var d = document.getElementById('doctorId').value;
        var day = document.getElementById('workDate').value;
        var n = parseInt(document.getElementById('maxNum').value, 10);
        if (!d) { alert('请选择医生'); return false; }
        if (!day) { alert('请选择出诊日期'); return false; }
        if (!(n >= 1 && n <= 50)) { alert('号源数需在 1—50 之间'); return false; }
        return true;
    }
</script>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
