<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="确认挂号"/>
<c:set var="nav" value="depts"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<%@ include file="/WEB-INF/views/common/patient_nav.jspf" %>

<div class="card">
    <div class="card-title"><h3>确认挂号信息</h3></div>

    <div class="alert alert-info">
        ${schedule.workDate} ${schedule.periodText} ｜ ${doctor.deptName} ｜ ${doctor.name} ${doctor.title}
        ｜ 挂号费 <b class="amount">￥${schedule.fee}</b>
    </div>

    <c:if test="${empty slots}">
        <div class="empty">该班次号源已约满，<a href="${ctx}/patient/schedule?doctorId=${doctor.id}">换个时段试试</a></div>
    </c:if>

    <c:if test="${not empty slots}">
        <form method="post" action="${ctx}/patient/book" onsubmit="return checkBook()">
            <h3>① 选择号序</h3>
            <div class="slot-grid">
                <c:forEach items="${slots}" var="slot" varStatus="st">
                    <label class="slot-chip ${st.first ? 'on' : ''}" onclick="pickSlot(this)">
                        <input type="radio" name="slotId" value="${slot.id}" ${st.first ? 'checked' : ''}/>
                        <span>${slot.seqNo} 号</span>
                    </label>
                </c:forEach>
            </div>

            <h3 class="mt24">② 选择就诊人</h3>
            <c:if test="${empty patients}">
                <div class="alert alert-error">
                    当前账号还没有就诊人档案，请先到
                    <a href="${ctx}/patient/patients">就诊人管理</a> 添加。
                </div>
            </c:if>
            <c:if test="${not empty patients}">
                <div class="form-grid">
                    <c:forEach items="${patients}" var="p" varStatus="st">
                        <label class="dept-card" style="cursor:pointer;display:block">
                            <input type="radio" name="patientId" value="${p.id}" ${st.first ? 'checked' : ''}/>
                            <b>${p.name}</b>
                            <span class="tag tag-gray" style="margin-left:6px">${p.relation}</span>
                            <div class="muted" style="font-size:13px;margin-top:4px">
                                ${p.genderText} · ${p.age} 岁 · ${p.idCardMask}
                            </div>
                        </label>
                    </c:forEach>
                </div>
            </c:if>

            <div class="form-actions">
                <button type="submit" class="btn btn-primary btn-lg" ${empty patients ? 'disabled' : ''}>确认挂号</button>
                <a class="btn btn-lg" href="${ctx}/patient/schedule?doctorId=${doctor.id}">返回</a>
            </div>
            <div class="hint mt8">提交后号源立即锁定；如需取消，请在就诊日前一天 24:00 前到「我的预约」操作。</div>
        </form>
    </c:if>
</div>

<script>
    function pickSlot(el) {
        var chips = document.querySelectorAll('.slot-chip');
        for (var i = 0; i < chips.length; i++) { chips[i].classList.remove('on'); }
        el.classList.add('on');
    }
    function checkBook() {
        var slot = document.querySelector('input[name=slotId]:checked');
        var patient = document.querySelector('input[name=patientId]:checked');
        if (!slot) { alert('请选择号序'); return false; }
        if (!patient) { alert('请选择就诊人'); return false; }
        return confirm('确认挂号并生成挂号费账单吗？');
    }
</script>

<%@ include file="/WEB-INF/views/common/patient_foot.jspf" %>
