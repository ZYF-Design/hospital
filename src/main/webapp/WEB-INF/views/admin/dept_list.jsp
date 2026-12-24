<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="科室管理"/>
<c:set var="nav" value="dept"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>科室树 <span class="sub">一级科室下可挂二级科室，患者端按此结构展示</span></h3>
        <a class="btn btn-sm btn-primary" href="${ctx}/admin/dept/edit">+ 新增科室</a>
    </div>

    <table class="table">
        <thead>
        <tr>
            <th>科室名称</th>
            <th>编码</th>
            <th>位置</th>
            <th>医生数</th>
            <th>排序</th>
            <th>状态</th>
            <th>操作</th>
        </tr>
        </thead>
        <tbody>
        <c:if test="${empty deptTree}">
            <tr><td colspan="7" class="table-empty">还没有科室，请先新增</td></tr>
        </c:if>
        <c:forEach items="${deptTree}" var="top">
            <tr>
                <td><b>${top.name}</b></td>
                <td>${top.code}</td>
                <td>${top.location}</td>
                <td class="num">${top.doctorCount}</td>
                <td class="num">${top.sortNo}</td>
                <td>
                    <c:choose>
                        <c:when test="${top.status eq 1}"><span class="tag tag-green">启用</span></c:when>
                        <c:otherwise><span class="tag tag-gray">停用</span></c:otherwise>
                    </c:choose>
                </td>
                <td>
                    <a class="btn btn-sm" href="${ctx}/admin/dept/edit?id=${top.id}">编辑</a>
                    <form method="post" action="${ctx}/admin/dept/delete" style="display:inline;margin:0"
                          onsubmit="return confirm('确定删除科室「${top.name}」吗？')">
                        <input type="hidden" name="id" value="${top.id}"/>
                        <button class="btn btn-sm btn-danger" type="submit">删除</button>
                    </form>
                </td>
            </tr>
            <c:forEach items="${top.children}" var="child">
                <tr>
                    <td class="muted">└─ ${child.name}</td>
                    <td>${child.code}</td>
                    <td>${child.location}</td>
                    <td class="num">${child.doctorCount}</td>
                    <td class="num">${child.sortNo}</td>
                    <td>
                        <c:choose>
                            <c:when test="${child.status eq 1}"><span class="tag tag-green">启用</span></c:when>
                            <c:otherwise><span class="tag tag-gray">停用</span></c:otherwise>
                        </c:choose>
                    </td>
                    <td>
                        <a class="btn btn-sm" href="${ctx}/admin/dept/edit?id=${child.id}">编辑</a>
                        <form method="post" action="${ctx}/admin/dept/delete" style="display:inline;margin:0"
                              onsubmit="return confirm('确定删除科室「${child.name}」吗？')">
                            <input type="hidden" name="id" value="${child.id}"/>
                            <button class="btn btn-sm btn-danger" type="submit">删除</button>
                        </form>
                    </td>
                </tr>
            </c:forEach>
        </c:forEach>
        </tbody>
    </table>
    <div class="hint mt8">删除受限：科室下还有子科室或医生时不允许删除，需先处理下级数据（防止产生孤儿记录）。</div>
</div>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
