# -*- coding: utf-8 -*-
"""生成《光伏地表覆盖分数-全球温度响应仿真分析》Word 文档"""
import numpy as np
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ========== 模型（与仿真脚本一致）==========
S0, A_LWR, B_LWR, C_HEAT = 1361.0, 210.2, 2.15, 2.08e8
C0, CO2_NOW = 280.0, 420.0
DERATE, EARTH_KM2, SEC_PER_YEAR = 0.55, 5.1e8, 3.156e7
GRID_EF, SYS_EFF, IRRADIANCE, CO2_KG_PER_PPM = 520.0, 0.6144, 1650.0, 2.13e12
A_LAND, A_OCEAN = 0.35, 0.06
MATS = {"传统组件": {"albedo": 0.16, "eff": 0.23},
        "高选择性增透增反组件": {"albedo": 0.60, "eff": 0.20}}
COVS = [1e-4, 1e-3, 1e-2, 1e-1]

a_surf = 0.29 * A_LAND + 0.71 * A_OCEAN
a_p_base = 0.248 + 0.425 * a_surf
F0 = 5.35 * np.log(CO2_NOW / C0)
T_EQ_BASE = (0.25 * (1 - a_p_base) * S0 + F0 - A_LWR) / B_LWR


def co2_ppm(f, eff):
    area_m2 = f * EARTH_KM2 * 1e6
    gen = area_m2 * IRRADIANCE * eff * SYS_EFF
    return gen * GRID_EF * 0.5 / 1000.0 / CO2_KG_PER_PPM


def simulate(f, mat):
    d_alpha = max(0.0, mat["albedo"] - A_LAND)
    a_p = a_p_base + 0.425 * d_alpha * f * DERATE
    ppm = co2_ppm(f, mat["eff"])
    c_eff = max(C0, CO2_NOW - ppm)
    F = 5.35 * np.log(c_eff / C0)
    T, ts = T_EQ_BASE, []
    for _ in range(101):
        ts.append(T - T_EQ_BASE)
        T += (0.25 * (1 - a_p) * S0 + F - A_LWR - B_LWR * T) / C_HEAT * SEC_PER_YEAR
    return np.array(ts), ppm, a_p


def decompose(f, mat):
    srm = -(0.25 * S0 * 0.425 * max(0.0, mat["albedo"] - A_LAND) * f * DERATE) / B_LWR
    c_eff = max(C0, CO2_NOW - co2_ppm(f, mat["eff"]))
    co2 = -(5.35 * np.log(CO2_NOW / c_eff)) / B_LWR
    return srm, co2


# 关键阈值
sat = {}
for n, m in MATS.items():
    sat[n] = (CO2_NOW - C0) / co2_ppm(1.0, m["eff"])
# 传统 vs 高选择性 反超点
fg = np.linspace(1e-4, 0.02, 4000)
d1 = np.array([simulate(f, MATS["传统组件"])[0][-1] for f in fg])
d2 = np.array([simulate(f, MATS["高选择性增透增反组件"])[0][-1] for f in fg])
idx = np.argmin(np.abs(d1 - d2))
f_cross = fg[idx]

# 边际效率（℃/万km²）
def slope(mat, sat_f):
    ppm_per = co2_ppm(1.0, mat["eff"])
    carbon = 5.35 * (ppm_per / CO2_NOW) / B_LWR      # 小 f 处线性斜率
    srm = 0.25 * S0 * 0.425 * max(0.0, mat["albedo"] - A_LAND) * DERATE / B_LWR
    return carbon + srm, srm

sl_trad, _ = slope(MATS["传统组件"], sat["传统组件"])
sl_hr, srm_hr = slope(MATS["高选择性增透增反组件"], sat["高选择性增透增反组件"])
per_wan = lambda s: s / (EARTH_KM2 / 1e4)

# ================= 文档 =================
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.54)
sec.left_margin = sec.right_margin = Cm(3.17)

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
st.paragraph_format.line_spacing = 1.5
st.paragraph_format.space_after = Pt(0)


def H(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 9)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    r.font.size = Pt(15 if level == 1 else 13 if level == 2 else 12)
    r.bold = True
    return p


def P(text, indent=True, align=None):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Pt(24)
    if align:
        p.alignment = align
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.font.size = Pt(12)
    return p


def CAP(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(9)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.font.size = Pt(10.5)
    r.bold = True


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:color"), "auto")
    el.set(qn("w:fill"), color)
    tcPr.append(el)


def TABLE(headers, rows, widths=None, note=None):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        c = t.rows[0].cells[j]
        c.text = ""
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        r.font.size = Pt(10.5)
        r.bold = True
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        shade(c, "EDF3F5")
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]
            c.text = ""
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(str(v))
            r.font.size = Pt(10.5)
            r.font.name = "Times New Roman"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    if note:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(9)
        r = p.add_run(note)
        r.font.size = Pt(9.5)
        r.italic = True
        r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    return t


# ---------- 标题 ----------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(4)
r = p.add_run("光伏地表覆盖分数对全球温度的影响仿真分析")
r.font.name = "Times New Roman"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
r.font.size = Pt(18)
r.bold = True
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(16)
r = p.add_run("——基于 GEBM 零维能量平衡模型的 100 年情景仿真与覆盖面积阈值研究")
r.font.name = "Times New Roman"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
r.font.size = Pt(12)

# ---------- 摘要 ----------
H("摘要", 1)
P(f"本文基于全球零维能量平衡模型（GEBM），设置光伏地表覆盖分数 0.0001、0.001、0.01、0.1 四档情景，"
  f"仿真 2020 年起 100 年全球地表温度演变过程，并对比传统光伏组件与高选择性增透增反组件的降温效果。"
  f"结果表明：光伏降温存在明显的饱和阈值——碳减排降温在 CO₂ 浓度降至前工业化水平（280 ppm）后不再增长，"
  f"传统组件在覆盖分数约 {sat['传统组件']:.4f}（{sat['传统组件']*EARTH_KM2/1e4:,.0f} 万km²）处达到降温上限"
  f"（ΔT≈{simulate(sat['传统组件'], MATS['传统组件'])[0][-1]:.4f} ℃）；高选择性组件在该点之后仍可依靠反射效应持续降温，"
  f"当覆盖分数达到 0.1 时其降温为传统组件的 {abs(simulate(0.1, MATS['高选择性增透增反组件'])[0][-1]) / abs(simulate(0.1, MATS['传统组件'])[0][-1]):.2f} 倍。"
  f"两组件降温效果的反转点位于覆盖分数约 {f_cross:.4f}（{f_cross*EARTH_KM2/1e4:,.0f} 万km²），"
  f"据此给出不同材料的最佳地表覆盖面积建议。")

# ---------- 1 模型与方法 ----------
H("1  模型与方法", 1)
H("1.1  全球零维能量平衡模型（GEBM）", 2)
P("全球地表温度变化由零维能量平衡方程控制：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("C·dT/dt = (S₀/4)·(1−αp) + 5.35·ln(C/C₀) − (A + B·T)")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P("式中：C 为地球系统热容量（2.08×10⁸ J·m⁻²·K⁻¹）；S₀ 为太阳常数（1361 W/m²）；αp 为行星反照率；"
  "C 为大气 CO₂ 浓度，C₀ = 280 ppm；A = 210.2 W/m²、B = 2.15 W/(m²·K) 为长波辐射线性参数化系数。"
  "模型时间常数 C/B ≈ 3.07 年，采用 1 年步长的显式 Euler 格式积分 100 年。")
P(f"无光伏基准情景下，行星反照率 αp₀ = 0.248 + 0.425×(0.29×{A_LAND} + 0.71×{A_OCEAN}) = {a_p_base:.4f}，"
  f"对应平衡温度 T_eq = {T_EQ_BASE:.2f} ℃，以此为温度变化的参考零点。")

H("1.2  光伏效应的两项修正", 2)
P("（1）行星反照率扰动（SRM 反射效应，瞬时生效）：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Δαp = 0.425·(αPV − α地表)·f·δ")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P(f"式中 f 为地表覆盖分数（占地球表面积 5.1×10⁸ km²），δ = {DERATE} 为反射工程折减系数"
  "（考虑组件污损、安装角度与阵列间隙）。仅当组件反照率高于陆地下垫面（0.35）时该项为负（降温）。")
P("（2）CO₂ 减排修正（绿电替代效应，随覆盖规模累积）：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("E = f·A_E·I·η·0.6144 ；  ΔC = E·EF·0.5 / (1000·2.13×10¹²)")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P("式中 A_E 为地球表面积（m²）；I = 1650 kWh/(m²·a) 为年辐照量；η 为组件转化效率；"
  "0.6144 为系统综合效率；EF = 520 gCO₂/kWh 为电网排放因子；0.5 为减排留存系数。"
  "有效 CO₂ 浓度取 max(280, 420 − ΔC)，即减排不能使浓度低于前工业化水平。")

H("1.3  情景设置", 2)
P("设置四档地表覆盖分数，覆盖约三个数量级，同时对比两种组件材料：")
TABLE(["材料类型", "组件反照率 αPV", "转化效率 η", "类别说明"],
      [["传统组件", "0.16", "23%", "以碳减排效应为主"],
       ["高选择性增透增反组件", "0.60", "20%", "兼具反射（SRM）与碳减排双重效应"]],
      widths=[4.2, 3.2, 2.8, 4.4],
      note="注：其余参数取 CODATA 2018 与 IPCC AR5 标准值；地表反照率陆地为 0.35、海洋为 0.06。")
TABLE(["覆盖分数 f", "对应面积（万km²）", "占地球表面积"],
      [["0.0001", "5", "0.01%"],
       ["0.001", "51", "0.1%"],
       ["0.01", "510", "1%"],
       ["0.1", "5,100", "10%"]],
      widths=[4.2, 5.2, 5.2])

# ---------- 2 仿真结果 ----------
H("2  仿真结果", 1)
H("2.1  温度演变曲线", 2)
P("图 1 给出两种组件在四档覆盖分数下的 100 年全球温度变化轨迹（相对无光伏基准）。"
  "所有曲线均呈现“先快速下降、后趋于平衡”的一阶响应特征：由于模型时间常数约 3.07 年，"
  "前 10 年即可完成约 95% 的降温响应，之后缓变趋稳。")
doc.add_picture("fig1_curves.png", width=Cm(15.0))
CAP("图 1  不同覆盖分数下的全球温度变化曲线（左：传统组件；右：高选择性增透增反组件）")

H("2.2  仿真结果汇总", 2)
rows = []
for n, m in MATS.items():
    for f in COVS:
        ts, ppm, a_p = simulate(f, m)
        srm, co2 = decompose(f, m)
        rows.append([n, f"{f:g}", f"{f*EARTH_KM2/1e4:,.0f}", f"{ts[-1]:.4f}",
                     f"{srm:.4f}", f"{co2:.4f}", f"{ppm:.2f}"])
TABLE(["材料", "覆盖分数", "面积（万km²）", "100年ΔT（℃）", "反射分量（℃）", "碳减排分量（℃）", "CO₂减排（ppm）"],
      rows, widths=[3.6, 2.0, 2.6, 2.6, 2.6, 2.8, 2.4],
      note="注：ΔT 为相对基准平衡温度的负值（降温）；两分量之和与 ΔT 在平衡态下严格相等。")

# ---------- 3 组件对比 ----------
H("3  组件对比分析", 1)
dt_trad_001 = simulate(0.01, MATS["传统组件"])[0][-1]
dt_hr_001 = simulate(0.01, MATS["高选择性增透增反组件"])[0][-1]
dt_trad_01 = simulate(0.1, MATS["传统组件"])[0][-1]
dt_hr_01 = simulate(0.1, MATS["高选择性增透增反组件"])[0][-1]
P(f"（1）小覆盖区间：传统组件略优。在覆盖分数 0.0001~0.001 区间，传统组件转化效率高 3 个百分点"
  f"（23% vs 20%），碳减排降温略强；高选择性组件的反射分量此时仅 {abs(decompose(1e-3, MATS['高选择性增透增反组件'])[0]):.4f} ℃，"
  f"不足以弥补效率损失。覆盖分数 0.01 时两者基本持平（{dt_trad_001:.4f} ℃ vs {dt_hr_001:.4f} ℃）。")
P(f"（2）反转点：覆盖分数约 {f_cross:.4f}（{f_cross*EARTH_KM2/1e4:,.0f} 万km²）。超过该点后，"
  f"传统组件因 CO₂ 浓度触及 280 ppm 下限而降温停滞，高选择性组件则依靠反射效应继续降温，实现反超。")
P(f"（3）大覆盖区间：高选择性组件优势显著。覆盖分数 0.1 时，传统组件 ΔT 为 {dt_trad_01:.4f} ℃（已饱和），"
  f"高选择性组件为 {dt_hr_01:.4f} ℃，后者为前者的 {abs(dt_hr_01)/abs(dt_trad_01):.2f} 倍；"
  f"其中反射分量 {abs(decompose(0.1, MATS['高选择性增透增反组件'])[0]):.4f} ℃，占其总降温的 "
  f"{abs(decompose(0.1, MATS['高选择性增透增反组件'])[0])/abs(dt_hr_01)*100:.1f}%。")
P("物理机理：传统组件反照率（0.16）低于陆地下垫面（0.35），反射项为零甚至轻微增温，只能依赖碳减排；"
  "高选择性组件的反照率（0.60）高于下垫面，反射项随覆盖面积线性增长，且不受 CO₂ 浓度下限约束，"
  "因而在规模化部署时成为主导降温机制。")

# ---------- 4 阈值分析 ----------
H("4  阈值分析", 1)
P("图 2 给出 100 年平衡降温随铺设面积变化的响应曲线（对数坐标），可识别三类阈值：")
doc.add_picture("fig2_threshold.png", width=Cm(15.0))
CAP("图 2  平衡降温-铺设面积响应曲线与碳减排饱和阈值")

H("4.1  碳减排饱和阈值", 2)
P(f"当 CO₂ 减排量使大气浓度降至 280 ppm 时，碳减排降温达到理论上限（约 1.01 ℃，对应辐射强迫 5.35·ln(1.5) ≈ 2.17 W/m²）。"
  f"该阈值对应的覆盖分数为：传统组件 {sat['传统组件']:.4f}（{sat['传统组件']*EARTH_KM2/1e4:,.0f} 万km²）、"
  f"高选择性组件 {sat['高选择性增透增反组件']:.4f}（{sat['高选择性增透增反组件']*EARTH_KM2/1e4:,.0f} 万km²）。"
  "超过该阈值后继续增加传统组件铺设面积不产生任何额外降温（表 1 中 0.01 与 0.1 两档结果完全相同即为此原因），属于无效投入。")

H("4.2  组件效益反转阈值", 2)
P(f"如前所述，两组件降温效果在覆盖分数 {f_cross:.4f}（{f_cross*EARTH_KM2/1e4:,.0f} 万km²）处发生反转。"
  "该阈值由“效率差（3 个百分点）”与“反射增益”的竞争决定：小于该面积时效率优势主导，大于该面积时反射优势主导。"
  "工程含义是：小规模示范项目两种组件差异不大；而面向气候目标的规模化部署应选择高选择性组件。")

H("4.3  边际效益递减阈值", 2)
P(f"单位面积降温效率（每万km²）在碳减排饱和前后差异明显：传统组件饱和前约 {per_wan(sl_trad)*1e3:.3f}×10⁻³ ℃/万km²，"
  f"饱和后归零；高选择性组件饱和前约 {per_wan(sl_hr)*1e3:.3f}×10⁻³ ℃/万km²，"
  f"饱和后仅剩反射增益约 {per_wan(srm_hr)*1e3:.3f}×10⁻³ ℃/万km²，边际效率降至饱和前的 "
  f"{srm_hr/sl_hr*100:.0f}%。因此高选择性组件在饱和点之后进入“低效但持续有效”的区间，是否继续扩建取决于成本约束与温控目标强度。")

# ---------- 5 最佳覆盖面积 ----------
H("5  不同材料的最佳地表覆盖面积建议", 1)
P("综合上述阈值，按“效益/成本”原则给出两种材料的推荐覆盖规模：")
TABLE(["材料类型", "最佳覆盖面积", "推荐依据", "超出后的后果"],
      [["传统组件",
        f"≤ {sat['传统组件']*EARTH_KM2/1e4:,.0f} 万km²（f ≈ {sat['传统组件']:.4f}）",
        "达到碳减排饱和点，ΔT ≈ 1.01 ℃，单位面积效益最高",
        "降温不再增长，仅增加建设与占地成本"],
       ["高选择性增透增反组件",
        f"分两阶段：\n第一阶段 {sat['高选择性增透增反组件']*EARTH_KM2/1e4:,.0f} 万km²；\n第二阶段视目标扩至 ≥ {f_cross*EARTH_KM2/1e4:,.0f} 万km² 以上",
        "第一阶段取得反射+碳减排双重满额效益；\n第二阶段反射效应接续贡献，突破碳减排上限",
        "第二阶段边际效率降至约 "
        f"{srm_hr/sl_hr*100:.0f}%，需权衡成本与温控目标"]],
      widths=[3.4, 4.6, 4.4, 3.4])
P(f"进一步地，若以 2 ℃ 温控目标为约束（需抵消约 0.9 ℃ 的额外升温），按饱和后反射效率 "
  f"{per_wan(srm_hr)*1e4:.2f}×10⁻⁴ ℃/万km² 估算，高选择性组件需在饱和面积基础上再扩约 "
  f"{0.9/(per_wan(srm_hr)*1e4)*100:.0f} 万km²；传统组件无论铺设多大面积均无法达到该目标，"
  "这是高选择性组件作为 SRM 技术路径的必要性所在。")

# ---------- 6 结论 ----------
H("6  结论", 1)
for i, t in enumerate([
    "GEBM 仿真表明，光伏部署的全球降温响应呈一阶动力学特征，约 10 年完成 95% 的响应，100 年时达到平衡。",
    f"碳减排降温存在硬上限（约 1.01 ℃），对应覆盖分数 {sat['传统组件']:.4f}（传统）与 {sat['高选择性增透增反组件']:.4f}（高选择性）。",
    f"传统与高选择性组件的降温效果在覆盖分数约 {f_cross:.4f}（{f_cross*EARTH_KM2/1e4:,.0f} 万km²）处反转；"
    "小规模时传统组件略优，规模化时高选择性组件优势迅速扩大。",
    f"覆盖分数 0.1 时，高选择性组件降温为传统组件的 {abs(dt_hr_01)/abs(dt_trad_01):.2f} 倍，"
    f"其中反射贡献占 {abs(decompose(0.1, MATS['高选择性增透增反组件'])[0])/abs(dt_hr_01)*100:.0f}%。",
    f"最佳覆盖面积：传统组件 ≤ {sat['传统组件']*EARTH_KM2/1e4:,.0f} 万km² 即达饱和；"
    f"高选择性组件推荐第一阶段 {sat['高选择性增透增反组件']*EARTH_KM2/1e4:,.0f} 万km²，"
    "面向温控目标可继续扩展，反射效应不受碳减排上限约束。",
], 1):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(24)
    r = p.add_run(f"（{i}）{t}")
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.font.size = Pt(12)

P("说明：本仿真采用 GEBM 模型自身的气候敏感度（λ ≈ 1/B = 0.465 K/(W/m²)）进行分量分解，"
  "与系统界面采用的 IPCC ECS 换算值 λ = 0.81 K/(W/m²) 存在口径差异；若采用后者，各项降温幅度将放大约 1.7 倍，"
  "但饱和阈值、反转点等相对结论不变。", indent=True)

doc.save(r"D:\华能\光伏地表覆盖分数-全球温度响应仿真分析.docx")
print("DOCX SAVED")
print(f"饱和阈值: 传统 {sat['传统组件']*EARTH_KM2/1e4:,.0f} 万km² | 高选择性 {sat['高选择性增透增反组件']*EARTH_KM2/1e4:,.0f} 万km²")
print(f"反转点: f={f_cross:.5f} ({f_cross*EARTH_KM2/1e4:,.0f} 万km²)")
print(f"边际效率: 传统 {per_wan(sl_trad)*1e4:.2f}e-4 | 高选择性 {per_wan(sl_hr)*1e4:.2f}e-4 | 饱和后反射 {per_wan(srm_hr)*1e4:.2f}e-4 ℃/万km²")
