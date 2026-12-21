package com.hnkj.hospital.dao;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/**
 * 统计 DAO：全部用原生 GROUP BY 聚合，一次查询出一组图数据，
 * 不在 Java 里把明细拉回来再循环统计（数据量大时那是灾难）。
 */
public class StatDao extends BaseDao {

    /** 近 N 天挂号量：返回 [日期, 数量]，缺失的日期补 0，折线图才不会断 */
    public List<String[]> regTrend(int days) {
        List<String[]> result = new ArrayList<>();
        LocalDate start = LocalDate.now().minusDays(days - 1L);
        List<String[]> rows = queryList(
                "SELECT work_date AS d, COUNT(*) AS c FROM t_appointment "
                        + "WHERE work_date >= ? GROUP BY work_date ORDER BY work_date",
                rs -> new String[]{dateStr(rs, "d"), String.valueOf(rs.getInt("c"))}, start.toString());

        for (int i = 0; i < days; i++) {
            String day = start.plusDays(i).toString();
            String count = "0";
            for (String[] row : rows) {
                if (day.equals(row[0])) {
                    count = row[1];
                    break;
                }
            }
            result.add(new String[]{day.substring(5), count});
        }
        return result;
    }

    /** 科室挂号量分布：返回 [科室名, 数量] */
    public List<String[]> deptDistribution(int days) {
        return queryList("SELECT dp.name AS n, COUNT(*) AS c FROM t_appointment a "
                        + "JOIN t_department dp ON dp.id = a.dept_id "
                        + "WHERE a.work_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY) "
                        + "GROUP BY dp.name ORDER BY c DESC",
                rs -> new String[]{rs.getString("n"), String.valueOf(rs.getInt("c"))}, days);
    }

    /** 医生工作量 Top N：返回 [医生名, 接诊量] */
    public List<String[]> doctorWorkload(int limit) {
        return queryList("SELECT d.name AS n, COUNT(*) AS c FROM t_appointment a "
                        + "JOIN t_doctor d ON d.id = a.doctor_id "
                        + "GROUP BY d.name ORDER BY c DESC LIMIT ?",
                rs -> new String[]{rs.getString("n"), String.valueOf(rs.getInt("c"))}, limit);
    }

    /** 爽约率（%）= 爽约数 / 总预约数 */
    public double noShowRate(int days) {
        long total = queryLong("SELECT COUNT(*) FROM t_appointment WHERE work_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)", days);
        if (total == 0) {
            return 0d;
        }
        long noShow = queryLong("SELECT COUNT(*) FROM t_appointment WHERE status = 'NO_SHOW' "
                + "AND work_date >= DATE_SUB(CURDATE(), INTERVAL ? DAY)", days);
        return Math.round(noShow * 1000.0 / total) / 10.0;
    }

    /** 某状态预约数（看板卡片用） */
    public long countByStatus(String status) {
        return queryLong("SELECT COUNT(*) FROM t_appointment WHERE status = ?", status);
    }

    public long countTodayByStatus(String status) {
        return queryLong("SELECT COUNT(*) FROM t_appointment WHERE work_date = CURDATE() AND status = ?", status);
    }

    /** 号源使用率（%）：已占用号源 / 已生成号源 */
    public double slotUsageRate() {
        long all = queryLong("SELECT COUNT(*) FROM t_slot WHERE status <> 3");
        if (all == 0) {
            return 0d;
        }
        long used = queryLong("SELECT COUNT(*) FROM t_slot WHERE status IN (1, 2)");
        return Math.round(used * 1000.0 / all) / 10.0;
    }
}
