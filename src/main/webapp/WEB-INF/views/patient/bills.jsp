<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="我的缴费"/>
<c:set var="nav" value="bills"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<div class="card">
    <div class="card-title">
        <h3>我的缴费 <span class="sub">挂号费与处方费统一在这里自助支付，支付方式由你自己选</span></h3>
        <span class="muted">待缴费 <b>${unpaidCount}</b> 笔</span>
    </div>

    <table class="table">
        <thead>
        <tr>
            <th>收费单号</th>
            <th>项目</th>
            <th>就诊人</th>
            <th>金额</th>
            <th>缴费状态</th>
            <th>支付方式</th>
            <th>缴费时间</th>
            <th>发票号</th>
            <th>操作</th>
        </tr>
        </thead>
        <tbody>
        <c:if test="${empty pageResult.list}">
            <tr><td colspan="9" class="table-empty">还没有费用记录</td></tr>
        </c:if>
        <c:forEach items="${pageResult.list}" var="b">
            <tr>
                <td class="nowrap">${b.billNo}</td>
                <td>
                    <c:choose>
                        <c:when test="${b.type eq 'REG'}"><span class="tag tag-blue">挂号费</span></c:when>
                        <c:otherwise><span class="tag tag-orange">处方费</span></c:otherwise>
                    </c:choose>
                    <c:if test="${not empty b.deptName}"> ${b.deptName}</c:if>
                    <c:if test="${not empty b.doctorName}"> · ${b.doctorName}</c:if>
                </td>
                <td>${b.patientName}</td>
                <td class="amount">￥${b.amount}</td>
                <td>
                    <c:choose>
                        <c:when test="${b.payStatus eq 0}"><span class="tag tag-red">未缴</span></c:when>
                        <c:when test="${b.payStatus eq 1}"><span class="tag tag-green">已缴</span></c:when>
                        <c:otherwise><span class="tag tag-gray">已退</span></c:otherwise>
                    </c:choose>
                </td>
                <td>${b.payWayText}</td>
                <td class="nowrap muted">${empty b.payTime ? '—' : b.payTime}</td>
                <td class="nowrap muted">${empty b.invoiceNo ? '—' : b.invoiceNo}</td>
                <td class="nowrap">
                    <c:choose>
                        <c:when test="${b.unpaid}">
                            <a class="btn btn-sm btn-primary" href="${ctx}/patient/pay?id=${b.id}">去支付</a>
                        </c:when>
                        <c:otherwise>
                            <span class="muted">—</span>
                        </c:otherwise>
                    </c:choose>
                </td>
            </tr>
        </c:forEach>
        </tbody>
    </table>

    <c:set var="pageUrl" value="${ctx}/patient/bills?"/>
    <%@ include file="/WEB-INF/views/common/pager.jspf" %>
</div>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
