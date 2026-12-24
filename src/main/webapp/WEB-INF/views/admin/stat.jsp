<%@ include file="/WEB-INF/views/common/taglib.jspf" %>
<c:set var="pageTitle" value="统计看板"/>
<c:set var="nav" value="stat"/>
<%@ include file="/WEB-INF/views/common/admin_head.jspf" %>

<div class="kpi-row">
    <div class="kpi">
        <div class="label">今日挂号总量</div>
        <div class="value">${cards.todayTotal}</div>
    </div>
    <div class="kpi teal">
        <div class="label">待就诊（已预约）</div>
        <div class="value">${cards.waiting}</div>
    </div>
    <div class="kpi green">
        <div class="label">累计接诊</div>
        <div class="value">${cards.visited}</div>
    </div>
    <div class="kpi orange">
        <div class="label">近 30 天爽约率</div>
        <div class="value">${cards.noShowRate}%</div>
    </div>
    <div class="kpi">
        <div class="label">号源使用率</div>
        <div class="value">${cards.slotUsage}%</div>
    </div>
</div>

<div class="card">
    <div class="card-title">
        <h3>近 7 天挂号量趋势</h3>
        <div class="meta muted">数据更新于 ${serverTime} ｜ 在线 ${applicationScope.onlineCount} 人</div>
    </div>
    <div id="trendChart" class="chart-box"></div>
</div>

<div class="card">
    <div class="card-title">
        <h3>科室挂号分布（近 30 天）</h3>
    </div>
    <div id="deptChart" class="chart-box"></div>
</div>

<div class="card">
    <div class="card-title">
        <h3>医生工作量 Top 6</h3>
    </div>
    <div id="doctorChart" class="chart-box"></div>
</div>

<div class="card">
    <div class="card-title"><h3>数据导出</h3></div>
    <form method="get" action="${ctx}/admin/stat/export" style="display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap">
        <div class="form-item">
            <label>开始日期</label>
            <input type="date" name="from"/>
        </div>
        <div class="form-item">
            <label>结束日期</label>
            <input type="date" name="to"/>
        </div>
        <button type="submit" class="btn btn-primary">导出挂号明细 CSV</button>
        <div class="hint">导出文件带 UTF-8 BOM，Excel 直接打开不乱码</div>
    </form>
</div>

<%-- ECharts：机房无外网时，把 echarts.min.js 下载到 static/js/ 并改成下面的本地路径即可 --%>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
<script>
    (function () {
        var trend = ${trendJson};
        var dept = ${deptJson};
        var doctor = ${doctorJson};

        if (typeof echarts === 'undefined') {
            document.getElementById('trendChart').innerHTML =
                '<div class="empty">未加载到 ECharts，请把 echarts.min.js 放到 static/js/ 目录（离线机房环境）</div>';
            return;
        }

        // 折线图：挂号量趋势
        var c1 = echarts.init(document.getElementById('trendChart'));
        c1.setOption({
            tooltip: { trigger: 'axis' },
            grid: { left: 48, right: 24, top: 24, bottom: 32 },
            xAxis: { type: 'category', data: trend.axis, axisLine: { lineStyle: { color: '#d9dde5' } } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f0f2f5' } } },
            series: [{
                name: '挂号量', type: 'line', smooth: true, data: trend.value,
                symbolSize: 7, itemStyle: { color: '#1677ff' },
                areaStyle: { color: 'rgba(22,119,255,.12)' }
            }]
        });

        // 饼图：科室分布
        var c2 = echarts.init(document.getElementById('deptChart'));
        c2.setOption({
            tooltip: { trigger: 'item', formatter: '{b}: {c} 人次 ({d}%)' },
            legend: { bottom: 0 },
            series: [{
                type: 'pie', radius: ['38%', '62%'], center: ['50%', '46%'],
                data: dept.data, label: { formatter: '{b}\n{c}' }
            }]
        });

        // 柱状图：医生工作量
        var c3 = echarts.init(document.getElementById('doctorChart'));
        c3.setOption({
            tooltip: { trigger: 'axis' },
            grid: { left: 48, right: 24, top: 24, bottom: 32 },
            xAxis: { type: 'category', data: doctor.axis, axisLine: { lineStyle: { color: '#d9dde5' } } },
            yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#f0f2f5' } } },
            series: [{
                name: '接诊量', type: 'bar', data: doctor.value, barWidth: 32,
                itemStyle: { color: '#13c2c2', borderRadius: [4, 4, 0, 0] }
            }]
        });

        window.addEventListener('resize', function () {
            c1.resize(); c2.resize(); c3.resize();
        });
    })();
</script>

<%@ include file="/WEB-INF/views/common/admin_foot.jspf" %>
