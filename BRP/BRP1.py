# ==============================
# BRP 批量需求计划 - Python 实现
# 功能：多层BOM展开 + 毛需求计算（不扣库存）
# ==============================

def brp_calculate(bom_data, product_code, production_qty):
    """
    BRP 批量需求运算
    :param bom_data: BOM 字典结构
    :param product_code: 要生产的成品编码
    :param production_qty: 生产数量
    :return: 所有物料毛需求汇总 dict
    """
    requirement = {}  # 最终需求汇总表

    # 递归展开 BOM
    def explode(item_code, required_qty):
        if item_code not in bom_data:
            # 最底层物料（原料），直接累加需求
            if item_code in requirement:
                requirement[item_code] += required_qty
            else:
                requirement[item_code] = required_qty
            return

        # 当前物料是半成品/成品，继续展开子件
        components = bom_data[item_code]
        for comp in components:
            comp_code = comp["code"]
            usage = comp["usage"]  # 单位用量
            scrap = comp["scrap"]  # 损耗率 0~1
            # 毛需求公式（BRP核心）
            real_req = required_qty * usage * (1 + scrap)

            # 递归展开子物料
            explode(comp_code, real_req)

    # 开始从成品展开
    explode(product_code, production_qty)
    return requirement


# ==============================
# 【模拟真实工厂 BOM 数据】
# 结构：成品 → 半成品 → 原材料
# ==============================
BOM = {
    "成品A": [
        {"code": "半成品B", "usage": 1, "scrap": 0.02},  # 损耗2%
        {"code": "螺丝", "usage": 4, "scrap": 0.05},  # 损耗5%
        {"code": "外壳", "usage": 1, "scrap": 0.01}
    ],
    "半成品B": [
        {"code": "PCB板", "usage": 1, "scrap": 0.03},
        {"code": "芯片U1", "usage": 1, "scrap": 0.00},
        {"code": "电容", "usage": 5, "scrap": 0.10}
    ]
}

# ==============================
# 【执行 BRP 运算】
# ==============================
if __name__ == "__main__":
    print("=" * 60)
    print("           BRP 批量需求计划运算结果")
    print("=" * 60)

    # 生产任务：生产 100 个 成品A
    final_product = "成品A"
    produce_qty = 100

    # 运行 BRP
    result = brp_calculate(BOM, final_product, produce_qty)

    # 打印输出
    print(f"生产任务：{final_product} × {produce_qty} 台\n")
    print(f"{'物料编码':<10}{'毛需求数量':<15}")
    print("-" * 40)
    for material, qty in result.items():
        print(f"{material:<10}{round(qty, 2):<15}")

    print("\n✅ BRP 运算完成（纯毛需求，不扣库存）")