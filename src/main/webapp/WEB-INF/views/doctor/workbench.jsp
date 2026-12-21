<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="医生工作台"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="topbar">
    <div class="brand">仁和医院<span>医生工作台</span></div>
    <div class="nav">
        <a href="${ctx}/doctor/workbench" class="active">候诊列表</a>
    </div>
    <div class="user">
        <span>${doctor.name} ${doctor.title} · ${doctor.deptName}</span>
        <a href="${ctx}/auth/logout">退出</a>
    </div>
</div>

<div class="container">
    <c:if test="${not empty sessionScope.flashMsg}">
        <div class="alert alert-success">${sessionScope.flashMsg}</div>
        <c:remove var="flashMsg" scope="session"/>
    </c:if>

    <div class="kpi-row">
        <div class="kpi">
            <div class="label">今日待诊</div>
            <div class="value">${waitingCount}</div>
        </div>
        <div class="kpi green">
            <div class="label">当前列表条数</div>
            <div class="value">${fn:length(appointments)}</div>
        </div>
        <div class="kpi teal">
            <div class="label">挂号费</div>
            <div class="value">￥${doctor.regFee}</div>
        </div>
    </div>

    <div class="card">
        <div class="card-title">
            <h3>候诊列表 <span class="sub">按号序就诊，叫号后再点「接诊」</span></h3>
            <form method="get" action="${ctx}/doctor/workbench" style="display:flex;gap:8px;margin:0">
                <input type="date" name="date" value="${date}" style="width:150px"/>
                <select name="status" style="width:120px">
                    <option value="" ${empty status ? 'selected' : ''}>全部</option>
                    <option value="BOOKED" ${status eq 'BOOKED' ? 'selected' : ''}>待诊</option>
                    <option value="VISITED" ${status eq 'VISITED' ? 'selected' : ''}>已接诊</option>
                    <option value="FINISHED" ${status eq 'FINISHED' ? 'selected' : ''}>已完成</option>
                </select>
                <button class="btn btn-sm btn-primary" type="submit">查询</button>
            </form>
        </div>

        <table class="table">
            <thead>
            <tr>
                <th>号序</th>
                <th>时段</th>
                <th>患者</th>
                <th>性别</th>
                <th>预约单号</th>
                <th>状态</th>
                <th>接诊时间</th>
                <th>操作</th>
            </tr>
            </thead>
            <tbody>
            <c:if test="${empty appointments}">
                <tr><td colspan="8" class="table-empty">${date} 没有符合条件的预约</td></tr>
            </c:if>
            <c:forEach items="${appointments}" var="a">
                <tr>
                    <td class="num"><b>${a.seqNo}</b></td>
                    <td>${a.periodText}</td>
                    <td>${a.patientName}</td>
                    <td>${a.patientGender eq 2 ? '女' : '男'}</td>
                    <td class="nowrap muted">${a.orderNo}</td>
                    <td>
                        <c:choose>
                            <c:when test="${a.status eq 'BOOKED'}"><span class="tag tag-blue">待诊</span></c:when>
                            <c:when test="${a.status eq 'VISITED'}"><span class="tag tag-orange">已接诊</span></c:when>
                            <c:when test="${a.status eq 'FINISHED'}"><span class="tag tag-green">已完成</span></c:when>
                            <c:when test="${a.status eq 'CANCELLED'}"><span class="tag tag-gray">已取消</span></c:when>
                            <c:otherwise><span class="tag tag-red">爽约</span></c:otherwise>
                        </c:choose>
                    </td>
                    <td class="nowrap muted">${a.visitTime}</td>
                    <td>
                        <c:choose>
                            <c:when test="${a.booked}">
                                <form method="post" action="${ctx}/doctor/visit" style="margin:0">
                                    <input type="hidden" name="appointmentId" value="${a.id}"/>
                                    <button type="submit" class="btn btn-sm btn-primary">接诊</button>
                                </form>
                            </c:when>
                            <c:otherwise>
                                <a class="btn btn-sm" href="${ctx}/doctor/record?appointmentId=${a.id}">查看病历</a>
                            </c:otherwise>
                        </c:choose>
                    </td>
                </tr>
            </c:forEach>
            </tbody>
        </table>
    </div>
</div>
</body>
</html>
