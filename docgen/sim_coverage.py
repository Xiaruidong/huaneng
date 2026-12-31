# -*- coding: utf-8 -*-
"""GEBM 覆盖率-温度响应仿真：传统组件 vs 高选择性增透增反组件"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ===== 模型常数（CODATA 2018 / IPCC AR5，与系统一致）=====
S0 = 1361.0
A_LWR = 210.2
B_LWR = 2.15
C_HEAT = 2.08e8
C0 = 280.0
CO2_NOW = 420.0
LAMBDA = 0.81
DERATE = 0.55
EARTH_KM2 = 5.1e8
SEC_PER_YEAR = 3.156e7
GRID_EF = 520.0       # gCO2/kWh
SYS_EFF = 0.6144      # 0.8*0.8*0.96
IRRADIANCE = 1650.0   # kWh/m2/yr
CO2_KG_PER_PPM = 2.13e12

A_LAND, A_OCEAN = 0.35, 0.06

MATERIALS = {
    "传统组件": {"albedo": 0.16, "eff": 0.23},
    "高选择性增透增反组件": {"albedo": 0.60, "eff": 0.20},
}
COVERAGES = [1e-4, 1e-3, 1e-2, 1e-1]
YEARS = 100

a_surf = 0.29 * A_LAND + 0.71 * A_OCEAN
a_p_base = 0.248 + 0.425 * a_surf
F_CO2_BASE = 5.35 * np.log(CO2_NOW / C0)
T_EQ_BASE = (0.25 * (1 - a_p_base) * S0 + F_CO2_BASE - A_LWR) / B_LWR


def co2_reduction_ppm(f, eff):
    area_m2 = f * EARTH_KM2 * 1e6
    gen_kwh = area_m2 * IRRADIANCE * eff * SYS_EFF
    kg = gen_kwh * GRID_EF * 0.5 / 1000.0
    return kg / CO2_KG_PER_PPM


def simulate(f, mat):
    """f: 地球表面积覆盖分数；返回 0-100 年 ΔT 序列（相对基准平衡态）"""
    d_alpha = max(0.0, mat["albedo"] - A_LAND)
    a_p = a_p_base + 0.425 * d_alpha * f * DERATE
    ppm = co2_reduction_ppm(f, mat["eff"])
    c_eff = max(C0, CO2_NOW - ppm)
    f_co2 = 5.35 * np.log(c_eff / C0)

    T = T_EQ_BASE
    ts = [0.0]
    for _ in range(YEARS):
        flux = 0.25 * (1 - a_p) * S0 + f_co2 - A_LWR - B_LWR * T
        T += flux / C_HEAT * SEC_PER_YEAR
        ts.append(T - T_EQ_BASE)
    return np.array(ts), ppm, a_p, (0.25 * a_p * 0)  # 占位


results = {}
curves = {}
for mname, mat in MATERIALS.items():
    for f in COVERAGES:
        ts, ppm, a_p, _ = simulate(f, mat)
        area_wan = f * EARTH_KM2 / 1e4
        key = f"{mname}|{f:g}"
        curves[key] = ts
        # 拆分 SRM 与碳减排贡献（平衡态）
        # 用 GEBM 自身敏感度 1/B 分解（与数值积分的平衡解自洽）
        dT_srm = -(0.25 * S0 * 0.425 * max(0.0, mat["albedo"] - A_LAND) * f * DERATE) / B_LWR
        c_eff = max(C0, CO2_NOW - ppm)
        dT_co2 = -(5.35 * np.log(CO2_NOW / c_eff)) / B_LWR
        results[key] = {
            "material": mname, "f": f, "area_wan_km2": round(area_wan, 1),
            "dT_100": round(float(ts[-1]), 4),
            "dT_srm": round(float(dT_srm), 4),
            "dT_co2": round(float(dT_co2), 4),
            "co2_ppm": round(float(ppm), 3),
            "alpha_p": round(float(a_p), 5),
        }

print("基准平衡温度 T_eq_base = %.4f ℃" % T_EQ_BASE)
print("基准行星反照率 = %.4f" % a_p_base)
print()
print(f"{'材料':<22}{'覆盖率':>10}{'面积(万km²)':>14}{'ΔT(℃)':>10}{'SRM(℃)':>10}{'碳减排(℃)':>12}{'CO2(ppm)':>10}")
for k, r in results.items():
    print(f"{r['material']:<22}{r['f']:>10g}{r['area_wan_km2']:>14,.0f}{r['dT_100']:>10.4f}"
          f"{r['dT_srm']:>10.4f}{r['dT_co2']:>12.4f}{r['co2_ppm']:>10.2f}")

# 细网格扫描（阈值分析）
f_grid = np.logspace(-4, -0.7, 120)
sweep = {}
for mname, mat in MATERIALS.items():
    vals = []
    for f in f_grid:
        ts, _, _, _ = simulate(f, mat)
        vals.append(ts[-1])
    sweep[mname] = np.array(vals)

with open("sim_results.json", "w", encoding="utf-8") as fp:
    json.dump({"base": {"T_eq": T_EQ_BASE, "alpha_p": a_p_base},
               "results": results,
               "sweep": {k: {"f": f_grid.tolist(), "dT": v.tolist()} for k, v in sweep.items()}},
              fp, ensure_ascii=False, indent=1)

# ===== 图1 温度演变曲线（双子图）=====
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
colors = ["#7FB3D5", "#5DADE2", "#2E86C1", "#1A5276"]
for ax, (mname, mat) in zip(axes, MATERIALS.items()):
    for i, f in enumerate(COVERAGES):
        ts = curves[f"{mname}|{f:g}"]
        ax.plot(np.arange(YEARS + 1), ts, lw=2, color=colors[i],
                label=f"f = {f:g}（{f*EARTH_KM2/1e4:,.0f} 万km²）")
    ax.axhline(0, color="#999", lw=0.8, ls="--")
    ax.set_xlabel("时间（年）", fontsize=11)
    ax.set_title(mname, fontsize=12, fontweight="bold")
    ax.grid(alpha=0.25, ls=":")
    ax.legend(fontsize=8.5, frameon=False, loc="lower left")
axes[0].set_ylabel("全球地表温度变化 ΔT（℃）", fontsize=11)
plt.tight_layout()
plt.savefig("fig1_curves.png", dpi=200)
plt.close()

# ===== 图2 阈值分析 =====
fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
for ax, (mname, mat) in zip(axes, MATERIALS.items()):
    dT = sweep[mname]
    area = f_grid * EARTH_KM2 / 1e4
    ax.plot(area, dT, lw=2.2, color="#2E86C1")
    ax.set_xscale("log")
    ax.set_xlabel("铺设面积（万km²，对数坐标）", fontsize=10.5)
    ax.set_ylabel("100 年平衡降温 ΔT（℃）", fontsize=10.5)
    ax.set_title(mname, fontsize=12, fontweight="bold")
    ax.grid(alpha=0.25, ls=":")
    for f in COVERAGES:
        idx = np.argmin(np.abs(f_grid - f))
        ax.plot(f * EARTH_KM2 / 1e4, dT[idx], "o", ms=6, color="#C0392B")
    # 标注 SRM 反超点（高选择性组件）
    if mat["albedo"] > A_LAND:
        dT_srm_line = -LAMBDA * 0.25 * S0 * (mat["albedo"] - A_LAND) * f_grid * DERATE
        dT_co2_all = dT - dT_srm_line  # 反解碳减排分量
        idx = np.argmin(np.abs(dT_srm_line + dT_co2_all))
        cross = np.argmax(np.abs(dT_srm_line) > np.abs(dT_co2_all))
        if cross > 0:
            ax.axvline(f_grid[cross] * EARTH_KM2 / 1e4, color="#E67E22", ls="--", lw=1.2)
            ax.text(f_grid[cross] * EARTH_KM2 / 1e4 * 1.05, dT.min() * 0.35,
                    "SRM 反超点\n%.0f 万km²" % (f_grid[cross] * EARTH_KM2 / 1e4),
                    fontsize=9, color="#E67E22")
plt.tight_layout()
plt.savefig("fig2_threshold.png", dpi=200)
plt.close()
print("\n图已生成: fig1_curves.png, fig2_threshold.png")
