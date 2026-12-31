# -*- coding: utf-8 -*-
"""覆盖率-温度响应仿真（软件口径）：
直接复用系统 quickCalculate 的计算式，保证数值与软件逐位一致；
时间序列按 GEBM 一阶响应 τ=C/B 展开，t→∞ 极限等于软件平衡解。
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

# ===== 软件口径常数（与 src/services/realApi.js 完全一致）=====
S0 = 1361.0
LAMBDA = 0.81          # quickCalculate: LAMBDA
C_CARBON = 1.4         # quickCalculate: C_CARBON
SRM_DERATE = 0.55      # quickCalculate: SRM_DERATE
A_REF_RATIO = 0.00392  # 200万km² 校准点
EARTH_KM2 = 5.1e8
B_LWR = 2.15
C_HEAT = 2.08e8
SEC_PER_YEAR = 3.156e7
TAU = (C_HEAT / B_LWR) / SEC_PER_YEAR  # ≈3.07 年，GEBM 一阶响应时间常数
CO2_NOW = 420.0
A_LAND = 0.35
YEAR_MAX = 100

MATS = {"传统组件": {"albedo": 0.16, "eff": 0.23},
        "高选择性增透增反组件": {"albedo": 0.60, "eff": 0.20}}
COVS = [1e-4, 1e-3, 1e-2, 1e-1]


def calc(f, mat):
    """与 quickCalculate 同式：返回 (ΔT, SRM分量, 碳减排分量, CO2减排ppm)"""
    d_alpha = max(0.0, mat["albedo"] - A_LAND)
    srm = LAMBDA * (S0 / 4) * d_alpha * f * SRM_DERATE
    carbon = C_CARBON * mat["eff"] * min(f / A_REF_RATIO, 1.3)
    ppm = max(0.0, CO2_NOW * (1 - np.exp(-carbon / (LAMBDA * 5.35))))
    return -(srm + carbon), srm, carbon, ppm


def curve(f, mat):
    """按 GEBM 一阶响应展开 0-100 年：ΔT(t)=ΔT_eq·(1-e^{-t/τ})"""
    dT, *_ = calc(f, mat)
    t = np.arange(YEAR_MAX + 1)
    return t, dT * (1 - np.exp(-t / TAU))


# ===== 8 组情景 =====
rows = []
curves = {}
for n, m in MATS.items():
    for f in COVS:
        dT, srm, carbon, ppm = calc(f, m)
        t, ts = curve(f, m)
        curves[f"{n}|{f:g}"] = (t, ts)
        rows.append({"material": n, "f": f, "area_wan": f * EARTH_KM2 / 1e4,
                     "dT": dT, "srm": -srm, "carbon": -carbon, "ppm": ppm})

print(f"τ = {TAU:.2f} 年")
print(f"{'材料':<24}{'f':>8}{'面积(万km²)':>13}{'ΔT(℃)':>10}{'反射(℃)':>10}{'碳减排(℃)':>11}{'CO2(ppm)':>10}")
for r in rows:
    print(f"{r['material']:<24}{r['f']:>8g}{r['area_wan']:>13,.0f}{r['dT']:>10.4f}"
          f"{r['srm']:>10.4f}{r['carbon']:>11.4f}{r['ppm']:>10.2f}")

# ===== 阈值（软件口径）=====
f_sat = 1.3 * A_REF_RATIO                      # 碳减排饱和（min 上限）
f_srm_dom = (C_CARBON * 0.20 * 1.3) / (LAMBDA * (S0 / 4) * 0.25 * SRM_DERATE)  # 反射超过碳减排
slope_hr = LAMBDA * (S0 / 4) * 0.25 * SRM_DERATE + C_CARBON * 0.20 / A_REF_RATIO
slope_hr_after = LAMBDA * (S0 / 4) * 0.25 * SRM_DERATE
slope_tr = C_CARBON * 0.23 / A_REF_RATIO
per_wan = lambda s: s / (EARTH_KM2 / 1e4)
print(f"\n碳减排饱和: f={f_sat:.5f} ({f_sat*EARTH_KM2/1e4:,.0f} 万km²)")
print(f"反射主导: f={f_srm_dom:.5f} ({f_srm_dom*EARTH_KM2/1e4:,.0f} 万km²)")
print(f"边际效率(℃/万km²): 传统饱和前 {per_wan(slope_tr)*1e4:.2f}e-4；"
      f"高选择性饱和前 {per_wan(slope_hr)*1e4:.2f}e-4，饱和后 {per_wan(slope_hr_after)*1e4:.2f}e-4 "
      f"({slope_hr_after/slope_hr*100:.0f}%)")

# ===== 图1 温度演变曲线 =====
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
colors = ["#7FB3D5", "#5DADE2", "#2E86C1", "#1A5276"]
for ax, (n, m) in zip(axes, MATS.items()):
    for i, f in enumerate(COVS):
        t, ts = curves[f"{n}|{f:g}"]
        ax.plot(t, ts, lw=2, color=colors[i],
                label=f"f = {f:g}（{f*EARTH_KM2/1e4:,.0f} 万km²）")
    ax.axhline(0, color="#999", lw=0.8, ls="--")
    ax.set_xlabel("时间（年）", fontsize=11)
    ax.set_title(n, fontsize=12, fontweight="bold")
    ax.grid(alpha=0.25, ls=":")
    ax.legend(fontsize=8.5, frameon=False, loc="lower left")
axes[0].set_ylabel("全球地表温度变化 ΔT（℃）", fontsize=11)
plt.tight_layout()
plt.savefig("fig1_curves_sw.png", dpi=200)
plt.close()

# ===== 图2 阈值分析 =====
fg = np.logspace(-4, -0.7, 300)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
for ax, (n, m) in zip(axes, MATS.items()):
    dT = np.array([calc(f, m)[0] for f in fg])
    area = fg * EARTH_KM2 / 1e4
    ax.plot(area, dT, lw=2.2, color="#2E86C1")
    ax.set_xscale("log")
    ax.set_xlabel("铺设面积（万km²，对数坐标）", fontsize=10.5)
    ax.set_ylabel("平衡降温 ΔT（℃）", fontsize=10.5)
    ax.set_title(n, fontsize=12, fontweight="bold")
    ax.grid(alpha=0.25, ls=":")
    for f in COVS:
        ax.plot(f * EARTH_KM2 / 1e4, calc(f, m)[0], "o", ms=6, color="#C0392B")
    ax.axvline(f_sat * EARTH_KM2 / 1e4, color="#E67E22", ls="--", lw=1.3)
    ax.text(f_sat * EARTH_KM2 / 1e4 * 1.06, dT.min() * 0.5,
            "碳减排饱和点\n260 万km²", fontsize=9.5, color="#E67E22")
plt.tight_layout()
plt.savefig("fig2_threshold_sw.png", dpi=200)
plt.close()

with open("sim_results_sw.json", "w", encoding="utf-8") as fp:
    json.dump({"rows": [{k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                         for k, v in r.items()} for r in rows],
               "tau": TAU, "f_sat": f_sat, "f_srm_dom": f_srm_dom,
               "slope": {"tr": slope_tr, "hr": slope_hr, "hr_after": slope_hr_after}},
              fp, ensure_ascii=False, indent=1)
print("\n图已生成: fig1_curves_sw.png, fig2_threshold_sw.png")
