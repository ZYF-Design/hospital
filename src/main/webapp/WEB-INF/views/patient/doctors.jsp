<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="${empty dept ? '选择医生' : dept.name}"/>
<c:set var="nav" value="depts"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>${empty dept ? '请选择科室' : dept.name} · 出诊医生
            <c:if test="${not empty dept}"><span class="sub">${dept.location}</span></c:if>
        </h3>
        <a class="btn btn-sm" href="${ctx}/patient/depts">返回科室</a>
    </div>

    <c:if test="${not empty dept.intro}">
        <div class="alert alert-info">${dept.intro}</div>
    </c:if>

    <c:if test="${empty doctors}">
        <div class="empty">该科室暂无出诊医生，请选择其他科室</div>
    </c:if>

    <div class="doctor-grid">
        <c:forEach items="${doctors}" var="doc">
            <div class="doctor-card">
                <c:choose>
                    <c:when test="${not empty doc.avatar}">
                        <img class="avatar" src="${ctx}/${doc.avatar}" alt="${doc.name}"/>
                    </c:when>
                    <c:otherwise>
                        <div class="avatar-text">${fn:substring(doc.name, 0, 1)}</div>
                    </c:otherwise>
                </c:choose>
                <div style="flex:1;min-width:0">
                    <div>
                        <span class="name">${doc.name}</span>
                        <span class="title-tag">${doc.title}</span>
                    </div>
                    <div class="spec">擅长：${empty doc.specialty ? '常见病诊治' : doc.specialty}</div>
                    <div class="flex-between">
                        <span class="fee">挂号费 ￥${doc.regFee}</span>
                        <a class="btn btn-sm btn-primary" href="${ctx}/patient/schedule?doctorId=${doc.id}">选择号源</a>
                    </div>
                </div>
            </div>
        </c:forEach>
    </div>
</div>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
