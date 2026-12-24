package com.hnkj.hospital.service;

import com.hnkj.hospital.dao.StatDao;
import com.hnkj.hospital.util.JsonUtil;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 统计服务（模块⑥「统计」）。
 * <p>
 * 数据库只负责聚合，Service 负责把结果整理成 ECharts 直接能吃的 JSON：
 * {"axis":["12-08","12-09"],"value":[3,5]}
 * 页面拿到后 setOption 即可，不在 JSP 里写 JS 拼字符串。
 */
public class StatService {

    private final StatDao statDao = new StatDao();

    /** 看板顶部卡片数据 */
    public Map<String, Object> cards() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("todayTotal", statDao.countTodayByStatus("BOOKED") + statDao.countTodayByStatus("VISITED")
                + statDao.countTodayByStatus("FINISHED") + statDao.countTodayByStatus("CANCELLED")
                + statDao.countTodayByStatus("NO_SHOW"));
        m.put("waiting", statDao.countByStatus("BOOKED"));
        m.put("visited", statDao.countByStatus("VISITED") + statDao.countByStatus("FINISHED"));
        m.put("noShowRate", statDao.noShowRate(30));
        m.put("slotUsage", statDao.slotUsageRate());
        return m;
    }

    /** 近 N 天挂号量折线 */
    public String trendJson(int days) {
        List<String[]> rows = statDao.regTrend(days);
        List<String> axis = new ArrayList<>();
        List<Integer> value = new ArrayList<>();
        for (String[] r : rows) {
            axis.add(r[0]);
            value.add(Integer.parseInt(r[1]));
        }
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("axis", axis);
        m.put("value", value);
        return JsonUtil.toJson(m);
    }

    /** 科室分布饼图：{name, value} 数组 */
    public String deptJson(int days) {
        List<Map<String, Object>> data = new ArrayList<>();
        for (String[] r : statDao.deptDistribution(days)) {
            Map<String, Object> item = new LinkedHashMap<>();
            item.put("name", r[0]);
            item.put("value", Integer.parseInt(r[1]));
            data.add(item);
        }
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("data", data);
        return JsonUtil.toJson(m);
    }

    /** 医生工作量柱状图 */
    public String doctorJson(int limit) {
        List<String[]> rows = statDao.doctorWorkload(limit);
        List<String> axis = new ArrayList<>();
        List<Integer> value = new ArrayList<>();
        for (String[] r : rows) {
            axis.add(r[0]);
            value.add(Integer.parseInt(r[1]));
        }
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("axis", axis);
        m.put("value", value);
        return JsonUtil.toJson(m);
    }

    /** 导出用：挂号明细（按日期区间），返回 CSV 文本 */
    public String exportAppointments(String dateFrom, String dateTo) {
        com.hnkj.hospital.dao.AppointmentDao dao = new com.hnkj.hospital.dao.AppointmentDao();
        List<com.hnkj.hospital.entity.Appointment> list = dao.page(null, null, dateFrom, dateTo, null, null, 1, 5000).getList();
        StringBuilder sb = new StringBuilder();
        sb.append(com.hnkj.hospital.util.CsvUtil.joinRow(java.util.Arrays.asList(
                "预约单号", "就诊日期", "时段", "号序", "患者", "科室", "医生", "状态", "挂号费", "下单时间")));
        for (com.hnkj.hospital.entity.Appointment a : list) {
            sb.append(com.hnkj.hospital.util.CsvUtil.joinRow(java.util.Arrays.asList(
                    a.getOrderNo(), a.getWorkDate(), a.getPeriodText(), String.valueOf(a.getSeqNo()),
                    a.getPatientName(), a.getDeptName(), a.getDoctorName(), a.getStatusText(),
                    String.valueOf(a.getFee()), a.getCreateTime())));
        }
        return sb.toString();
    }
}
