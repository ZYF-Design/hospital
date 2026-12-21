<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="选择号源"/>
<c:set var="nav" value="depts"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>${doctor.name} · ${doctor.title}
            <span class="sub">${doctor.deptName} ｜ 挂号费 ￥${doctor.regFee}</span>
        </h3>
        <a class="btn btn-sm" href="${ctx}/patient/doctors?deptId=${doctor.deptId}">返回医生列表</a>
    </div>

    <div class="alert alert-info">
        显示今天起 7 天内的出诊安排。每个班次上午 / 下午独立放号，余号实时变化，请尽快确认。
    </div>

    <c:if test="${empty schedules}">
        <div class="empty">该医生近 7 天暂无排班，请选择其他医生</div>
    </c:if>

    <c:forEach items="${schedules}" var="s">
        <div class="period-row">
            <div class="head">
                <div>
                    <b>${s.workDate}</b>
                    <span class="tag tag-blue" style="margin-left:8px">${s.periodText}</span>
                    <span class="muted" style="margin-left:8px">${s.deptName}</span>
                </div>
                <div>
                    <c:choose>
                        <c:when test="${s.availableCount > 0}">
                            <span class="tag tag-green">余号 ${s.availableCount}</span>
                            <a class="btn btn-sm btn-primary" style="margin-left:10px"
                               href="${ctx}/patient/confirm?scheduleId=${s.id}">去预约</a>
                        </c:when>
                        <c:otherwise>
                            <span class="tag tag-gray">已约满</span>
                        </c:otherwise>
                    </c:choose>
                </div>
            </div>
            <div class="muted" style="font-size:13px">
                放号 ${s.maxNum} 个 · 已约 ${s.bookedCount} 个 · 费用 ￥${s.fee}
            </div>
        </div>
    </c:forEach>
</div>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
