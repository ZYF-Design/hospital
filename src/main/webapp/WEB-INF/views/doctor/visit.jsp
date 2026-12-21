<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="接诊与处方"/>
<%@ include file="/WEB-INF/views/common/head.jspf" %>
<div class="topbar">
    <div class="brand">仁和医院<span>医生工作台</span></div>
    <div class="nav">
        <a href="${ctx}/doctor/workbench">候诊列表</a>
        <a href="#" class="active">接诊</a>
    </div>
    <div class="user">
        <span>${sessionScope.loginUser.realName}</span>
        <a href="${ctx}/auth/logout">退出</a>
    </div>
</div>

<div class="container">
    <c:if test="${not empty sessionScope.flashMsg}">
        <div class="alert alert-success">${sessionScope.flashMsg}</div>
        <c:remove var="flashMsg" scope="session"/>
    </c:if>

    <div class="card">
        <div class="card-title">
            <h3>患者信息</h3>
            <a class="btn btn-sm" href="${ctx}/doctor/workbench">返回候诊列表</a>
        </div>
        <div class="form-grid">
            <div class="form-item"><label>就诊人</label><div><b>${appointment.patientName}</b></div></div>
            <div class="form-item"><label>预约单号</label><div>${appointment.orderNo}</div></div>
            <div class="form-item"><label>就诊时间</label><div>${appointment.workDate} ${appointment.periodText} · ${appointment.seqNo} 号</div></div>
            <div class="form-item"><label>当前状态</label><div><span class="tag tag-blue">${appointment.statusText}</span></div></div>
        </div>
    </div>

    <div class="card">
        <div class="card-title"><h3>病历</h3></div>
        <form method="post" action="${ctx}/doctor/saveRecord" onsubmit="return checkRecord()">
            <input type="hidden" name="appointmentId" value="${appointment.id}"/>
            <div class="form-grid">
                <div class="form-item full">
                    <label>主诉</label>
                    <textarea name="chief" maxlength="500" placeholder="如：咳嗽 3 天，伴咽痛">${record.chief}</textarea>
                </div>
                <div class="form-item full">
                    <label>诊断 <span class="req">*</span></label>
                    <textarea name="diagnosis" id="diagnosis" maxlength="500" placeholder="如：急性上呼吸道感染">${record.diagnosis}</textarea>
                </div>
                <div class="form-item full">
                    <label>医嘱</label>
                    <textarea name="advice" maxlength="500" placeholder="如：多饮水，注意休息，3 天后复诊">${record.advice}</textarea>
                </div>
            </div>

            <h3 class="mt24">处方 <span class="sub muted">金额 = 数量 × 单价，由服务端重新计算</span></h3>
            <table class="table" id="drugTable">
                <thead>
                <tr>
                    <th style="width:22%">药品名称</th>
                    <th style="width:14%">规格</th>
                    <th style="width:10%">数量</th>
                    <th style="width:12%">单价(元)</th>
                    <th style="width:20%">用法用量</th>
                    <th style="width:10%">小计</th>
                    <th style="width:8%">操作</th>
                </tr>
                </thead>
                <tbody>
                <c:forEach items="${prescription.items}" var="it">
                    <tr>
                        <td><input type="text" name="drugName" value="${it.drugName}" maxlength="100"/></td>
                        <td><input type="text" name="spec" value="${it.spec}" maxlength="50"/></td>
                        <td><input type="number" name="quantity" value="${it.quantity}" min="1" max="999" oninput="calc()"/></td>
                        <td><input type="number" name="unitPrice" value="${it.unitPrice}" min="0" step="0.01" oninput="calc()"/></td>
                        <td><input type="text" name="usageDesc" value="${it.usageDesc}" maxlength="200"/></td>
                        <td class="num subtotal">${it.amount}</td>
                        <td><button type="button" class="btn btn-sm btn-danger" onclick="delRow(this)">删除</button></td>
                    </tr>
                </c:forEach>
                <c:if test="${empty prescription.items}">
                    <tr>
                        <td><input type="text" name="drugName" maxlength="100" placeholder="药品名称"/></td>
                        <td><input type="text" name="spec" maxlength="50" placeholder="规格"/></td>
                        <td><input type="number" name="quantity" value="1" min="1" max="999" oninput="calc()"/></td>
                        <td><input type="number" name="unitPrice" value="0.00" min="0" step="0.01" oninput="calc()"/></td>
                        <td><input type="text" name="usageDesc" maxlength="200" placeholder="如：口服 一日三次"/></td>
                        <td class="num subtotal">0.00</td>
                        <td><button type="button" class="btn btn-sm btn-danger" onclick="delRow(this)">删除</button></td>
                    </tr>
                </c:if>
                </tbody>
            </table>
            <div class="flex-between mt16">
                <button type="button" class="btn btn-sm" onclick="addRow()">+ 添加一行</button>
                <div>处方合计：<span class="amount" id="total">0.00</span> 元</div>
            </div>

            <div class="form-actions">
                <button type="submit" class="btn btn-primary btn-lg">保存病历与处方</button>
                <a class="btn btn-lg" href="${ctx}/doctor/workbench">返回</a>
            </div>
        </form>
    </div>

    <c:if test="${appointment.status eq 'VISITED'}">
        <div class="card">
            <div class="card-title"><h3>结束本次就诊</h3></div>
            <form method="post" action="${ctx}/doctor/finish" style="margin:0"
                  onsubmit="return confirm('确认结束该患者本次就诊？状态将变为「已完成」。')">
                <input type="hidden" name="appointmentId" value="${appointment.id}"/>
                <button type="submit" class="btn btn-primary">完成就诊</button>
            </form>
        </div>
    </c:if>
</div>

<script>
    function addRow() {
        var tb = document.querySelector('#drugTable tbody');
        var tr = document.createElement('tr');
        tr.innerHTML = '<td><input type="text" name="drugName" maxlength="100" placeholder="药品名称"/></td>'
            + '<td><input type="text" name="spec" maxlength="50" placeholder="规格"/></td>'
            + '<td><input type="number" name="quantity" value="1" min="1" max="999" oninput="calc()"/></td>'
            + '<td><input type="number" name="unitPrice" value="0.00" min="0" step="0.01" oninput="calc()"/></td>'
            + '<td><input type="text" name="usageDesc" maxlength="200" placeholder="如：口服 一日三次"/></td>'
            + '<td class="num subtotal">0.00</td>'
            + '<td><button type="button" class="btn btn-sm btn-danger" onclick="delRow(this)">删除</button></td>';
        tb.appendChild(tr);
        calc();
    }
    function delRow(btn) {
        var tr = btn.closest('tr');
        tr.parentNode.removeChild(tr);
        calc();
    }
    function calc() {
        var rows = document.querySelectorAll('#drugTable tbody tr');
        var total = 0;
        for (var i = 0; i < rows.length; i++) {
            var q = parseFloat(rows[i].querySelector('input[name=quantity]').value) || 0;
            var p = parseFloat(rows[i].querySelector('input[name=unitPrice]').value) || 0;
            var sub = Math.round(q * p * 100) / 100;
            rows[i].querySelector('.subtotal').innerHTML = sub.toFixed(2);
            total += sub;
        }
        document.getElementById('total').innerHTML = total.toFixed(2);
    }
    function checkRecord() {
        if (!document.getElementById('diagnosis').value.trim()) {
            alert('请填写诊断结论');
            return false;
        }
        return true;
    }
    calc();
</script>
</body>
</html>
