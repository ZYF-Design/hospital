<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="收费管理"/>
<c:set var="nav" value="bill"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="kpi-row">
    <div class="kpi">
        <div class="label">今日收入（已缴）</div>
        <div class="value">￥${todayIncome}</div>
    </div>
    <div class="kpi orange">
        <div class="label">筛选结果条数</div>
        <div class="value">${pageResult.total}</div>
    </div>
</div>

<div class="card">
    <div class="alert alert-info" style="margin-bottom:14px">
        缴费方式由患者在「我的缴费」中自助选择（支付宝 / 微信 / 现金），此处只做查看与统计，不再手动收费。
    </div>
    <div class="card-title">
        <h3>收费单列表 <span class="sub">挂号费 + 处方费 · 支付方式与发票号均来自患者端支付结果</span></h3>
    </div>

    <form method="get" action="${ctx}/admin/bill/list" style="display:flex;gap:8px;margin-bottom:14px;flex-wrap:wrap">
        <select name="payStatus" style="width:140px">
            <option value="">全部缴费状态</option>
            <option value="0" ${payStatus eq 0 ? 'selected' : ''}>未缴</option>
            <option value="1" ${payStatus eq 1 ? 'selected' : ''}>已缴</option>
            <option value="2" ${payStatus eq 2 ? 'selected' : ''}>已退</option>
        </select>
        <select name="type" style="width:140px">
            <option value="">全部类型</option>
            <option value="REG" ${type eq 'REG' ? 'selected' : ''}>挂号费</option>
            <option value="PRESCRIPTION" ${type eq 'PRESCRIPTION' ? 'selected' : ''}>处方费</option>
        </select>
        <input type="text" name="keyword" value="${keyword}" placeholder="收费单号或患者姓名" style="width:220px"/>
        <button class="btn btn-primary" type="submit">查询</button>
        <a class="btn" href="${ctx}/admin/bill/list">重置</a>
    </form>

    <table class="table">
        <thead>
        <tr>
            <th>收费单号</th>
            <th>关联预约单</th>
            <th>患者</th>
            <th>类型</th>
            <th>金额</th>
            <th>缴费状态</th>
            <th>支付方式</th>
            <th>缴费时间</th>
            <th>发票号</th>
        </tr>
        </thead>
        <tbody>
        <c:if test="${empty pageResult.list}">
            <tr><td colspan="9" class="table-empty">没有符合条件的收费单</td></tr>
        </c:if>
        <c:forEach items="${pageResult.list}" var="b">
            <tr>
                <td class="nowrap">${b.billNo}</td>
                <td class="nowrap muted">${empty b.orderNo ? '—' : b.orderNo}</td>
                <td>${b.patientName}</td>
                <td>
                    <c:choose>
                        <c:when test="${b.type eq 'REG'}"><span class="tag tag-blue">挂号费</span></c:when>
                        <c:otherwise><span class="tag tag-orange">处方费</span></c:otherwise>
                    </c:choose>
                </td>
                <td class="amount">￥${b.amount}</td>
                <td>
                    <c:choose>
                        <c:when test="${b.payStatus eq 0}"><span class="tag tag-red">未缴</span></c:when>
                        <c:when test="${b.payStatus eq 1}"><span class="tag tag-green">已缴</span></c:when>
                        <c:otherwise><span class="tag tag-gray">已退</span></c:otherwise>
                    </c:choose>
                </td>
                <td>${b.payWayText}</td>
                <td class="nowrap muted">${b.payTime}</td>
                <td class="nowrap muted">${empty b.invoiceNo ? '—' : b.invoiceNo}</td>
            </tr>
        </c:forEach>
        </tbody>
    </table>

    <c:set var="pageUrl" value="${ctx}/admin/bill/list?payStatus=${payStatus}&amp;type=${type}&amp;keyword=${keyword}&amp;"/>
    <%@ include file="/WEB-INF/views/common/pager.jspf" %>
</div>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
