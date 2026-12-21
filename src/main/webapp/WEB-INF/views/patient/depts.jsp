<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="预约挂号"/>
<c:set var="nav" value="depts"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<c:if test="${empty sessionScope.loginUser}">
    <div class="alert alert-info">
        您当前未登录，可以先浏览科室与医生；点「查看医生 / 去预约」时系统会引导您登录或注册。
        <a href="${ctx}/auth/login" style="font-weight:600">立即登录</a>　
        <a href="${ctx}/auth/register" style="font-weight:600">注册新账号</a>
    </div>
</c:if>

<div class="card">
    <div class="card-title">
        <h3>选择科室 <span class="sub">按科室挂号 · 共 ${fn:length(deptTree)} 个一级科室</span></h3>
        <span class="muted">在线 ${applicationScope.onlineCount} 人</span>
    </div>

    <c:if test="${empty deptTree}">
        <div class="empty">暂无可用科室，请联系管理员</div>
    </c:if>

    <div class="dept-grid">
        <c:forEach items="${deptTree}" var="d">
            <div class="dept-card">
                <div class="name">${d.name}</div>
                <div class="intro">${empty d.intro ? '暂无科室简介' : d.intro}</div>
                <div class="foot">
                    <span>${empty d.location ? '门诊楼' : d.location}</span>
                    <span>${d.doctorCount} 位医生</span>
                </div>
                <c:if test="${not empty d.children}">
                    <div class="kids">
                        <c:forEach items="${d.children}" var="child">
                            <a href="${ctx}/patient/doctors?deptId=${child.id}">${child.name}</a>
                        </c:forEach>
                    </div>
                </c:if>
                <div class="mt16">
                    <a class="btn btn-sm btn-primary" href="${ctx}/patient/doctors?deptId=${d.id}">查看医生</a>
                </div>
            </div>
        </c:forEach>
    </div>
</div>

<div class="card">
    <div class="card-title"><h3>挂号流程</h3></div>
    <div class="muted">
        ① 选择科室 → ② 选择医生 → ③ 选择就诊日期与时段（上午/下午）→ ④ 选择号序与就诊人 → ⑤ 确认挂号（生成预约单与挂号费账单）
        <br/>号源实时扣减，同一号源只能被一个人占用；就诊前一天 24:00 前可在「我的预约」中自助取消。
    </div>
</div>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
