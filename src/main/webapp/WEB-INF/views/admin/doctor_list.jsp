<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="医生管理"/>
<c:set var="nav" value="doctor"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>医生列表 <span class="sub">共 ${pageResult.total} 条</span></h3>
        <a class="btn btn-sm btn-primary" href="${ctx}/admin/doctor/edit">+ 新增医生</a>
    </div>

    <form method="get" action="${ctx}/admin/doctor/list" style="display:flex;gap:8px;margin-bottom:14px">
        <select name="deptId" style="width:180px">
            <option value="0">全部科室</option>
            <c:forEach items="${deptFlat}" var="d">
                <option value="${d.id}" ${deptId eq d.id ? 'selected' : ''}>
                    <c:if test="${d.parentId ne 0}">　└ </c:if>${d.name}
                </option>
            </c:forEach>
        </select>
        <input type="text" name="keyword" value="${keyword}" placeholder="姓名或擅长方向" style="width:220px"/>
        <button class="btn btn-primary" type="submit">查询</button>
        <a class="btn" href="${ctx}/admin/doctor/list">重置</a>
    </form>

    <table class="table">
        <thead>
        <tr>
            <th>头像</th>
            <th>姓名</th>
            <th>职称</th>
            <th>科室</th>
            <th>擅长方向</th>
            <th>挂号费</th>
            <th>登录账号</th>
            <th>状态</th>
            <th>操作</th>
        </tr>
        </thead>
        <tbody>
        <c:if test="${empty pageResult.list}">
            <tr><td colspan="9" class="table-empty">没有符合条件的医生</td></tr>
        </c:if>
        <c:forEach items="${pageResult.list}" var="d">
            <tr>
                <td>
                    <c:choose>
                        <c:when test="${not empty d.avatar}">
                            <img class="avatar" style="width:36px;height:36px;flex:0 0 36px" src="${ctx}/${d.avatar}" alt="头像"/>
                        </c:when>
                        <c:otherwise>
                            <div class="avatar-text" style="width:36px;height:36px;font-size:14px;flex:0 0 36px">${fn:substring(d.name,0,1)}</div>
                        </c:otherwise>
                    </c:choose>
                </td>
                <td><b>${d.name}</b></td>
                <td>${d.title}</td>
                <td>${d.deptName}</td>
                <td class="muted">${d.specialty}</td>
                <td class="amount">￥${d.regFee}</td>
                <td>${d.username}</td>
                <td>
                    <c:choose>
                        <c:when test="${d.status eq 1}"><span class="tag tag-green">出诊中</span></c:when>
                        <c:otherwise><span class="tag tag-gray">停诊</span></c:otherwise>
                    </c:choose>
                </td>
                <td class="nowrap">
                    <a class="btn btn-sm" href="${ctx}/admin/doctor/edit?id=${d.id}">编辑</a>
                    <form method="post" action="${ctx}/admin/doctor/delete" style="display:inline;margin:0"
                          onsubmit="return confirm('确定删除医生「${d.name}」吗？已有排班的医生不允许删除。')">
                        <input type="hidden" name="id" value="${d.id}"/>
                        <button class="btn btn-sm btn-danger" type="submit">删除</button>
                    </form>
                </td>
            </tr>
        </c:forEach>
        </tbody>
    </table>

    <c:set var="pageUrl" value="${ctx}/admin/doctor/list?deptId=${deptId}&amp;keyword=${keyword}&amp;"/>
    <%@ include file="/WEB-INF/views/common/pager.jspf" %>
</div>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
