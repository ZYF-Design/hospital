package com.hnkj.hospital.util;

import java.util.ArrayList;
import java.util.List;

/**
 * 分页结果封装。JSP 里通过 ${page.list}、${page.totalPages} 读取，
 * 页码条用 JSTL 循环渲染。
 *
 * @param <T> 列表元素类型
 */
public class Page<T> {

    private int pageNo = 1;
    private int pageSize = 10;
    private long total = 0;
    private List<T> list = new ArrayList<>();

    public Page() {
    }

    public Page(int pageNo, int pageSize) {
        this.pageNo = Math.max(1, pageNo);
        this.pageSize = pageSize <= 0 ? 10 : pageSize;
    }

    /** LIMIT 的偏移量 */
    public int getOffset() {
        return (pageNo - 1) * pageSize;
    }

    public int getTotalPages() {
        if (total <= 0) {
            return 0;
        }
        return (int) ((total + pageSize - 1) / pageSize);
    }

    public boolean isHasPrev() {
        return pageNo > 1;
    }

    public boolean isHasNext() {
        return pageNo < getTotalPages();
    }

    public int getPrevPage() {
        return Math.max(1, pageNo - 1);
    }

    public int getNextPage() {
        return Math.min(Math.max(1, getTotalPages()), pageNo + 1);
    }

    public boolean isEmpty() {
        return list == null || list.isEmpty();
    }

    public int getPageNo() {
        return pageNo;
    }

    public void setPageNo(int pageNo) {
        this.pageNo = Math.max(1, pageNo);
    }

    public int getPageSize() {
        return pageSize;
    }

    public void setPageSize(int pageSize) {
        this.pageSize = pageSize <= 0 ? 10 : pageSize;
    }

    public long getTotal() {
        return total;
    }

    public void setTotal(long total) {
        this.total = total;
    }

    public List<T> getList() {
        return list;
    }

    public void setList(List<T> list) {
        this.list = list == null ? new ArrayList<>() : list;
    }
}
