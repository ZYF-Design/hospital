package com.hnkj.hospital.entity;

import java.math.BigDecimal;

/**
 * 处方明细：一行一种药品。amount = quantity * unitPrice，由 Service 计算后写入，
 * 前端传上来的价格一律不信任（防止改价）。
 */
public class PrescriptionItem {

    private Integer id;
    private Integer prescriptionId;
    private String drugName;
    private String spec;
    private Integer quantity;
    private BigDecimal unitPrice;
    private BigDecimal amount;
    private String usageDesc;

    public Integer getId() { return id; }
    public void setId(Integer id) { this.id = id; }
    public Integer getPrescriptionId() { return prescriptionId; }
    public void setPrescriptionId(Integer prescriptionId) { this.prescriptionId = prescriptionId; }
    public String getDrugName() { return drugName; }
    public void setDrugName(String drugName) { this.drugName = drugName; }
    public String getSpec() { return spec; }
    public void setSpec(String spec) { this.spec = spec; }
    public Integer getQuantity() { return quantity; }
    public void setQuantity(Integer quantity) { this.quantity = quantity; }
    public BigDecimal getUnitPrice() { return unitPrice; }
    public void setUnitPrice(BigDecimal unitPrice) { this.unitPrice = unitPrice; }
    public BigDecimal getAmount() { return amount; }
    public void setAmount(BigDecimal amount) { this.amount = amount; }
    public String getUsageDesc() { return usageDesc; }
    public void setUsageDesc(String usageDesc) { this.usageDesc = usageDesc; }
}
