<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" session="false" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%--
    入口页：
      · 未登录  → 患者挂号首页（可自由浏览科室，挂号时才要求登录/注册）
      · 患者    → 患者挂号首页
      · 医生    → 医生工作台
      · 挂号员  → 后台统计看板
--%>
<c:set var="ctx" value="${pageContext.request.contextPath}"/>
<c:choose>
    <c:when test="${sessionScope.loginUser.role eq 'DOCTOR'}">
        <c:redirect url="/doctor/workbench"/>
    </c:when>
    <c:when test="${sessionScope.loginUser.role eq 'ADMIN'}">
        <c:redirect url="/admin/stat/index"/>
    </c:when>
    <c:otherwise>
        <c:redirect url="/patient/depts"/>
    </c:otherwise>
</c:choose>
