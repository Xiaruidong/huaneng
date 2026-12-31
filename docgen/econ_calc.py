# -*- coding: utf-8 -*-
"""成本-效益算例（1 km² 标准单元）与图表"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ===== 经济参数 =====
CR = 0.06                 # 折现率
LIFE = 25                 # 组件寿命（年）
PV_CAPEX = 785.0          # 传统光伏单位投资 元/m²（1.09亿美元/km²）
COAT_NOW, COAT_TGT = 300.0, 10.0   # 高反射镀膜成本 现状/目标 元/m²
MIRROR_CAPEX = 144.0      # 全反射镜面 20美元/m²
OPEX_RATE = 0.015         # 年运维占投资比例
PRICE_KWH = 0.35          # 上网电价 元/kWh
CARBON_PRICE = 576.0      # 碳价 80美元/吨 × 7.2 元/美元
IRD, SYS_EFF = 1650.0, 0.6144
EF, RETENTION = 0.52, 0.5  # kgCO2/kWh、留存系数
SRM_T_PER_M2 = 0.1        # Δα=1 时每 m² 年等效碳减排（吨）
A_LAND = 0.35
ANN = (1 - (1 + CR) ** -LIFE) / CR   # 年金现值因子

SCHEMES = [
    ("传统光伏", 0.16, 0.23, PV_CAPEX),
    ("HR-PV（现状镀膜）", 0.60, 0.20, PV_CAPEX + COAT_NOW),
    ("HR-PV（目标镀膜）", 0.60, 0.20, PV_CAPEX + COAT_TGT),
    ("全反射镜面", 0.95, 0.00, MIRROR_CAPEX),
]


def econ(albedo, eff, unit_cost, area_km2=1.0, carbon_price=None):
    m2 = area_km2 * 1e6
    capex = m2 * unit_cost
    gen = m2 * IRD * eff * SYS_EFF
    rev_e = gen * PRICE_KWH
    co2_t = gen * EF * RETENTION / 1000
    cp = CARBON_PRICE if carbon_price is None else carbon_price
    d_alpha = max(0.0, albedo - A_LAND)
    rev_c = co2_t * cp
    rev_srm = d_alpha * SRM_T_PER_M2 * m2 * cp
    opex = capex * OPEX_RATE
    net = rev_e + rev_c + rev_srm - opex
    npv = net * ANN - capex
    return dict(capex=capex / 1e8, rev_e=rev_e / 1e8, rev_c=rev_c / 1e8,
                rev_srm=rev_srm / 1e8, opex=opex / 1e8, net=net / 1e8,
                npv=npv / 1e8, payback=capex / net,
                co2_kt=co2_t / 1000, gen_gwh=gen / 1e6)


rows = []
print(f"年金现值因子 ANN({CR:.0%},{LIFE}年) = {ANN:.4f}")
print(f"{'方案':<20}{'投资(亿元)':>10}{'发电(亿)':>9}{'碳(亿)':>8}{'反射(亿)':>9}"
      f"{'运维(亿)':>9}{'年净收益(亿)':>13}{'NPV(亿)':>9}{'回收期(年)':>10}")
for name, alb, eff, cost in SCHEMES:
    r = econ(alb, eff, cost)
    rows.append((name, r))
    print(f"{name:<20}{r['capex']:>10.2f}{r['rev_e']:>9.3f}{r['rev_c']:>8.3f}{r['rev_srm']:>9.3f}"
          f"{r['opex']:>9.3f}{r['net']:>13.3f}{r['npv']:>9.2f}{r['payback']:>10.1f}")

# ===== 图3：收益结构与净现值 =====
fig, ax = plt.subplots(figsize=(10, 4.4))
names = [n for n, _ in rows]
x = np.arange(len(names))
w = 0.55
e = [r["rev_e"] for _, r in rows]
c = [r["rev_c"] for _, r in rows]
s = [r["rev_srm"] for _, r in rows]
o = [r["opex"] for _, r in rows]
ax.bar(x, e, w, label="发电收入", color="#5DADE2")
ax.bar(x, c, w, bottom=e, label="碳减排收益", color="#48C9B0")
ax.bar(x, s, w, bottom=np.array(e) + np.array(c), label="反射(SRM)收益", color="#F5B041")
ax.bar(x, [-v for v in o], w, label="运维成本", color="#E59866")
for i, (n, r) in enumerate(rows):
    ax.text(i, e[i] + c[i] + s[i] + 0.05, f"净收益\n{r['net']:.2f} 亿元/年",
            ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.text(i, -max(o) - 0.35, f"NPV\n{r['npv']:+.2f} 亿元", ha="center", va="top",
            fontsize=8.5, color="#C0392B" if r["npv"] > 0 else "#7F8C8D")
ax.axhline(0, color="#666", lw=0.9)
ax.set_xticks(x)
ax.set_xticklabels(names, fontsize=10.5)
ax.set_ylabel("金额（亿元 / 年，1 km² 标准单元）", fontsize=10.5)
ax.set_title("1 km² 标准单元的年收益结构与全生命周期净现值", fontsize=12, fontweight="bold")
ax.legend(fontsize=9, frameon=False, ncol=4, loc="upper right")
ax.grid(axis="y", alpha=0.25, ls=":")
ax.set_ylim(-max(o) - 1.2, e[0] + c[0] + 1.6)
plt.tight_layout()
plt.savefig("fig3_econ.png", dpi=200)
plt.close()

# ===== 敏感性：镀膜成本 × 碳价 → NPV =====
coat_grid = np.array([10, 30, 50, 100, 200, 300], float)
cp_grid = np.array([200, 400, 576, 800], float)
print("\n敏感性（HR-PV NPV，亿元@1km²）：")
print("镀膜(元/m²)\\碳价(元/t) " + " ".join(f"{v:>7.0f}" for v in cp_grid))
sens = {}
for cc in coat_grid:
    line = []
    for cp in cp_grid:
        r = econ(0.60, 0.20, PV_CAPEX + cc, carbon_price=cp)
        line.append(r["npv"])
    sens[cc] = line
    print(f"{cc:>16.0f} " + " ".join(f"{v:>7.2f}" for v in line))

with open("econ_results.json", "w", encoding="utf-8") as fp:
    import json
    json.dump({"rows": [(n, r) for n, r in rows], "ann": ANN,
               "sens": {str(k): v for k, v in sens.items()}}, fp, ensure_ascii=False, indent=1, default=float)
print("\n图已生成: fig3_econ.png")
