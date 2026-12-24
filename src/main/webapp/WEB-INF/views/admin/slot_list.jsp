<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="号源明细"/>
<c:set var="nav" value="schedule"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>${schedule.workDate} ${schedule.periodText} · ${schedule.doctorName}
            <span class="sub">${schedule.deptName} ｜ 号源 ${schedule.maxNum} 个</span>
        </h3>
        <a class="btn btn-sm" href="${ctx}/admin/schedule/list">返回排班</a>
    </div>

    <div class="alert alert-info">
        号源状态：可预约 / 已预约 / 已就诊 / 停诊。version 是乐观锁版本号，
        每被占用或退回一次 +1——并发抢号时数据库靠它判断「你读到的是不是最新版本」。
    </div>

    <table class="table">
        <thead>
        <tr><th>号序</th><th>状态</th><th>版本号</th><th>挂号费</th></tr>
        </thead>
        <tbody>
        <c:if test="${empty slots}">
            <tr><td colspan="4" class="table-empty">该班次还没有生成号源，可在排班列表中点「生成号源」</td></tr>
        </c:if>
        <c:forEach items="${slots}" var="s">
            <tr>
                <td class="num"><b>${s.seqNo}</b></td>
                <td>
                    <c:choose>
                        <c:when test="${s.status eq 0}"><span class="tag tag-green">可预约</span></c:when>
                        <c:when test="${s.status eq 1}"><span class="tag tag-blue">已预约</span></c:when>
                        <c:when test="${s.status eq 2}"><span class="tag tag-gray">已就诊</span></c:when>
                        <c:otherwise><span class="tag tag-red">停诊</span></c:otherwise>
                    </c:choose>
                </td>
                <td class="num muted">${s.version}</td>
                <td class="amount">￥${s.fee}</td>
            </tr>
        </c:forEach>
        </tbody>
    </table>
</div>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
