<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="排班与号源"/>
<c:set var="nav" value="schedule"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>出诊排班 <span class="sub">共 ${pageResult.total} 条 · 排班时自动生成号源</span></h3>
        <a class="btn btn-sm btn-primary" href="${ctx}/admin/schedule/create">+ 新增排班</a>
    </div>

    <form method="get" action="${ctx}/admin/schedule/list" style="display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap">
        <select name="doctorId" style="width:200px">
            <option value="0">全部医生</option>
            <c:forEach items="${doctors}" var="d">
                <option value="${d.id}" ${doctorId eq d.id ? 'selected' : ''}>${d.name}（${d.deptName}）</option>
            </c:forEach>
        </select>
        <input type="date" name="dateFrom" value="${dateFrom}" style="width:150px"/>
        <span style="align-self:center">至</span>
        <input type="date" name="dateTo" value="${dateTo}" style="width:150px"/>
        <button class="btn btn-primary" type="submit">查询</button>
        <a class="btn" href="${ctx}/admin/schedule/list">重置</a>
    </form>

    <table class="table">
        <thead>
        <tr>
            <th>日期</th>
            <th>时段</th>
            <th>医生</th>
            <th>科室</th>
            <th>号源</th>
            <th>已约</th>
            <th>余号</th>
            <th>挂号费</th>
            <th>状态</th>
            <th>操作</th>
        </tr>
        </thead>
        <tbody>
        <c:if test="${empty pageResult.list}">
            <tr><td colspan="10" class="table-empty">没有符合条件的排班</td></tr>
        </c:if>
        <c:forEach items="${pageResult.list}" var="s">
            <tr>
                <td class="nowrap"><b>${s.workDate}</b></td>
                <td><span class="tag tag-blue">${s.periodText}</span></td>
                <td>${s.doctorName}</td>
                <td>${s.deptName}</td>
                <td class="num">${s.maxNum}</td>
                <td class="num">${s.bookedCount}</td>
                <td class="num">${s.remainCount}</td>
                <td class="amount">￥${s.fee}</td>
                <td>
                    <c:choose>
                        <c:when test="${s.status eq 1}"><span class="tag tag-green">正常出诊</span></c:when>
                        <c:otherwise><span class="tag tag-red">已停诊</span></c:otherwise>
                    </c:choose>
                    <c:if test="${not s.generated}">
                        <span class="tag tag-orange">未生成号源</span>
                    </c:if>
                </td>
                <td class="nowrap">
                    <a class="btn btn-sm" href="${ctx}/admin/schedule/slots?id=${s.id}">号源明细</a>
                    <c:choose>
                        <c:when test="${s.status eq 1}">
                            <form method="post" action="${ctx}/admin/schedule/stop" style="display:inline;margin:0"
                                  onsubmit="return confirm('停诊后未预约的号源将关闭，确定吗？')">
                                <input type="hidden" name="id" value="${s.id}"/>
                                <button class="btn btn-sm btn-danger" type="submit">停诊</button>
                            </form>
                        </c:when>
                        <c:otherwise>
                            <form method="post" action="${ctx}/admin/schedule/resume" style="display:inline;margin:0">
                                <input type="hidden" name="id" value="${s.id}"/>
                                <button class="btn btn-sm" type="submit">恢复</button>
                            </form>
                        </c:otherwise>
                    </c:choose>
                    <c:if test="${not s.generated}">
                        <form method="post" action="${ctx}/admin/schedule/generate" style="display:inline;margin:0">
                            <input type="hidden" name="id" value="${s.id}"/>
                            <button class="btn btn-sm" type="submit">生成号源</button>
                        </form>
                    </c:if>
                    <form method="post" action="${ctx}/admin/schedule/delete" style="display:inline;margin:0"
                          onsubmit="return confirm('确定删除该排班吗？已有预约的不能删除。')">
                        <input type="hidden" name="id" value="${s.id}"/>
                        <button class="btn btn-sm btn-danger" type="submit">删除</button>
                    </form>
                </td>
            </tr>
        </c:forEach>
        </tbody>
    </table>

    <c:set var="pageUrl" value="${ctx}/admin/schedule/list?doctorId=${doctorId}&amp;dateFrom=${dateFrom}&amp;dateTo=${dateTo}&amp;"/>
    <%@ include file="/WEB-INF/views/common/pager.jspf" %>
</div>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
