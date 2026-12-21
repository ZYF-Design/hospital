<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="我的预约"/>
<c:set var="nav" value="appointments"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<c:if test="${unpaidCount > 0}">
    <div class="alert alert-info">
        您有 <b>${unpaidCount}</b> 笔费用待缴纳，
        <a href="${ctx}/patient/bills" style="font-weight:600">去缴费 →</a>
    </div>
</c:if>

<div class="card">
    <div class="card-title">
        <h3>我的预约 <span class="sub">共 ${pageResult.total} 条</span></h3>
        <form method="get" action="${ctx}/patient/appointments" style="margin:0">
            <select name="status" onchange="this.form.submit()" style="width:140px;display:inline-block">
                <option value="" ${empty status ? 'selected' : ''}>全部状态</option>
                <option value="BOOKED" ${status eq 'BOOKED' ? 'selected' : ''}>已预约</option>
                <option value="VISITED" ${status eq 'VISITED' ? 'selected' : ''}>已就诊</option>
                <option value="FINISHED" ${status eq 'FINISHED' ? 'selected' : ''}>已完成</option>
                <option value="CANCELLED" ${status eq 'CANCELLED' ? 'selected' : ''}>已取消</option>
                <option value="NO_SHOW" ${status eq 'NO_SHOW' ? 'selected' : ''}>爽约</option>
            </select>
        </form>
    </div>

    <table class="table">
        <thead>
        <tr>
            <th>预约单号</th>
            <th>就诊人</th>
            <th>科室 / 医生</th>
            <th>就诊时间</th>
            <th>号序</th>
            <th>挂号费</th>
            <th>状态</th>
            <th>操作</th>
        </tr>
        </thead>
        <tbody>
        <c:if test="${empty pageResult.list}">
            <tr><td colspan="8" class="table-empty">还没有预约记录，<a href="${ctx}/patient/depts">去挂号</a></td></tr>
        </c:if>
        <c:forEach items="${pageResult.list}" var="a">
            <tr>
                <td class="nowrap">${a.orderNo}</td>
                <td>${a.patientName}</td>
                <td>${a.deptName} / ${a.doctorName}</td>
                <td class="nowrap">${a.workDate} ${a.periodText}</td>
                <td class="num">${a.seqNo}</td>
                <td class="amount">￥${a.fee}</td>
                <td>
                    <c:choose>
                        <c:when test="${a.status eq 'BOOKED'}"><span class="tag tag-blue">已预约</span></c:when>
                        <c:when test="${a.status eq 'VISITED'}"><span class="tag tag-green">已就诊</span></c:when>
                        <c:when test="${a.status eq 'FINISHED'}"><span class="tag tag-green">已完成</span></c:when>
                        <c:when test="${a.status eq 'CANCELLED'}"><span class="tag tag-gray">已取消</span></c:when>
                        <c:otherwise><span class="tag tag-red">爽约</span></c:otherwise>
                    </c:choose>
                </td>
                <td>
                    <c:if test="${a.booked}">
                        <form method="post" action="${ctx}/patient/cancel" style="margin:0"
                              onsubmit="return confirm('确定取消该预约吗？号源将退回号池。')">
                            <input type="hidden" name="id" value="${a.id}"/>
                            <button type="submit" class="btn btn-sm btn-danger">取消预约</button>
                        </form>
                    </c:if>
                    <c:if test="${not a.booked}">
                        <span class="muted">—</span>
                    </c:if>
                </td>
            </tr>
        </c:forEach>
        </tbody>
    </table>

    <c:set var="pageUrl" value="${ctx}/patient/appointments?status=${status}&amp;"/>
    <%@ include file="/WEB-INF/views/common/pager.jspf" %>
</div>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
