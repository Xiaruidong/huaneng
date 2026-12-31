# -*- coding: utf-8 -*-
"""生成《光伏地表覆盖分数-全球温度响应仿真分析》（软件口径版）"""
import numpy as np
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ===== 软件口径（与 quickCalculate 一致）=====
S0, LAMBDA, C_CARBON, DERATE, A_REF = 1361.0, 0.81, 1.4, 0.55, 0.00392
EARTH_KM2, B_LWR, C_HEAT, CO2_NOW, A_LAND = 5.1e8, 2.15, 2.08e8, 420.0, 0.35
TAU = (C_HEAT / B_LWR) / 3.156e7
MATS = {"传统组件": {"albedo": 0.16, "eff": 0.23},
        "高选择性增透增反组件": {"albedo": 0.60, "eff": 0.20}}
COVS = [1e-4, 1e-3, 1e-2, 1e-1]


def calc(f, m):
    d = max(0.0, m["albedo"] - A_LAND)
    srm = LAMBDA * (S0 / 4) * d * f * DERATE
    carbon = C_CARBON * m["eff"] * min(f / A_REF, 1.3)
    ppm = max(0.0, CO2_NOW * (1 - np.exp(-carbon / (LAMBDA * 5.35))))
    return srm, carbon, ppm


F_SAT = 1.3 * A_REF                                        # 0.005096
F_SRM_DOM = (C_CARBON * 0.20 * 1.3) / (LAMBDA * (S0 / 4) * 0.25 * DERATE)
SLOPE_TR = C_CARBON * 0.23 / A_REF
SLOPE_HR = LAMBDA * (S0 / 4) * 0.25 * DERATE + C_CARBON * 0.20 / A_REF
SLOPE_HR_AF = LAMBDA * (S0 / 4) * 0.25 * DERATE
per_wan = lambda s: s / (EARTH_KM2 / 1e4)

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


def P(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(24)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.font.size = Pt(12)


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

H("摘要")
trad01 = calc(0.01, MATS["传统组件"])
hr01 = calc(0.01, MATS["高选择性增透增反组件"])
trad001 = calc(1e-4, MATS["传统组件"])
hr001 = calc(1e-4, MATS["高选择性增透增反组件"])
trad01t = -(trad01[0] + trad01[1])
hr01t = -(hr01[0] + hr01[1])
trad001t = -(trad001[0] + trad001[1])
hr001t = -(hr001[0] + hr001[1])
trad_max = -C_CARBON * 0.23 * 1.3
hr01_ratio = hr01t / trad01t
hr001_ratio = hr001t / trad001t
hr01_rect = hr01[0] / hr01t * 100

P("本文基于全球零维能量平衡模型（GEBM），设置光伏地表覆盖分数 0.0001、0.001、0.01、0.1 四档情景，"
  "仿真 100 年全球地表温度演变过程，对比传统光伏组件与高选择性增透增反组件的降温效果，并分析阈值、"
  "给出不同材料的最佳地表覆盖面积。仿真所采用的计算式与软件系统一致（气候敏感度 λ=0.81 K/(W/m²)、"
  "碳减排系数 1.4 ℃/单位效率、反射工程折减 0.55），结果与软件输出逐位相同。")
P(f"结果表明：碳减排降温在覆盖分数 {F_SAT:.4f}（{F_SAT*EARTH_KM2/1e4:,.0f} 万km²）处饱和"
  f"（传统组件 ΔT 稳定于 {trad_max:.4f} ℃）；高选择性组件由于具备反射效应，即使在小覆盖规模下也优于传统组件"
  f"（覆盖分数 0.0001 时为传统组件的 {hr001_ratio:.2f} 倍，0.01 时为 {hr01_ratio:.2f} 倍），"
  f"且在碳减排饱和后仍可依靠反射持续降温。据此建议：传统组件铺设不宜超过 {F_SAT*EARTH_KM2/1e4:,.0f} 万km²；"
  f"高选择性组件第一阶段以 {F_SAT*EARTH_KM2/1e4:,.0f} 万km² 取得双重效应满额，"
  f"超过 {F_SRM_DOM*EARTH_KM2/1e4:,.0f} 万km² 后反射成为主导机制。")

# ---------- 1 模型与方法 ----------
H("1  模型与方法")
H("1.1  全球零维能量平衡模型（GEBM）", 2)
P("全球地表温度变化由零维能量平衡方程描述：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("C·dT/dt = (S₀/4)·(1−αp) + 5.35·ln(C/C₀) − (A + B·T)")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P("式中：C 为地球系统热容量（2.08×10⁸ J·m⁻²·K⁻¹）；S₀ = 1361 W/m²；αp 为行星反照率；"
  "C₀ = 280 ppm；A = 210.2 W/m²、B = 2.15 W/(m²·K)。模型时间常数 τ = C/B ≈ 3.07 年，"
  "即系统对辐射强迫的响应呈一阶指数特征：约 3 年完成 63%、10 年完成 96% 的调整，100 年时完全达到平衡。")
P("本文使用软件系统同一套参数与计算式求解平衡降温量，并按 GEBM 一阶响应将其展开为 0—100 年时间序列：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ΔT(t) = ΔT_eq · (1 − e^(−t/τ))")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P("该处理保证 t→∞ 的极限值与软件输出的平衡降温严格相等，二者可逐位对照。")

H("1.2  光伏效应的两项修正（软件同式）", 2)
P("（1）行星反照率扰动（SRM 反射效应，瞬时生效）：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ΔT_SRM = −λ·(S₀/4)·(αPV − α地表)·f·δ")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P(f"式中 λ = {LAMBDA} K/(W/m²) 为气候敏感度；f 为地表覆盖分数；δ = {DERATE} 为反射工程折减系数。"
  "仅当组件反照率高于陆地下垫面（0.35）时该项降温，否则取零（传统组件即属此类）。")
P("（2）CO₂ 减排修正（绿电替代效应，随铺设规模累积后饱和）：")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ΔT_CO₂ = −C_carbon·η·min(f/f₂₀₀, 1.3)")
r.font.name = "Times New Roman"
r.font.size = Pt(11.5)
r.italic = True
P(f"式中 C_carbon = {C_CARBON} ℃/单位效率；η 为组件转化效率；f₂₀₀ = {A_REF}（对应 200 万km² 的校准点）；"
  "上限系数 1.3 表示碳减排潜力的工程上限（相应 CO₂ 减排约 39 ppm）。")

H("1.3  情景设置", 2)
P("设置四档地表覆盖分数（跨越三个数量级），同时对比两种组件材料：")
TABLE(["材料类型", "组件反照率 αPV", "转化效率 η", "类别说明"],
      [["传统组件", "0.16", "23%", "反照率低于地表，仅碳减排降温"],
       ["高选择性增透增反组件", "0.60", "20%", "反射（SRM）+ 碳减排双重效应"]],
      widths=[4.2, 3.2, 2.8, 4.4])
TABLE(["覆盖分数 f", "对应面积（万km²）", "占地球表面积"],
      [["0.0001", "5", "0.01%"], ["0.001", "51", "0.1%"],
       ["0.01", "510", "1%"], ["0.1", "5,100", "10%"]],
      widths=[4.2, 5.2, 5.2])

# ---------- 2 仿真结果 ----------
H("2  仿真结果")
H("2.1  温度演变曲线", 2)
P("图 1 为两种组件在四档覆盖分数下的 100 年全球温度变化轨迹（相对无光伏基准）。"
  "受 τ ≈ 3.07 年的一阶响应控制，各曲线在前 10 年即完成约 96% 的降温，随后趋于各自的平衡值；"
  "平衡值随覆盖面积增大而增大，并在碳减排饱和后停止变化（传统组件两条大覆盖曲线完全重合）。")
doc.add_picture("fig1_curves_sw.png", width=Cm(15.0))
CAP("图 1  不同覆盖分数下的全球温度变化曲线（左：传统组件；右：高选择性增透增反组件）")

H("2.2  仿真结果汇总", 2)
rows = []
for n, m in MATS.items():
    for f in COVS:
        srm, carbon, ppm = calc(f, m)
        rows.append([n, f"{f:g}", f"{f*EARTH_KM2/1e4:,.0f}", f"{-(srm+carbon):.4f}",
                     f"{srm:.4f}", f"{carbon:.4f}", f"{ppm:.2f}"])
TABLE(["材料", "覆盖分数", "面积（万km²）", "平衡ΔT（℃）", "反射分量（℃）", "碳减排分量（℃）", "CO₂减排（ppm）"],
      rows, widths=[3.6, 2.0, 2.6, 2.6, 2.6, 2.8, 2.4],
      note="注：表中数值由软件系统同一计算式求得，与系统界面输出逐位一致（保留 4 位小数）。")

# ---------- 3 组件对比 ----------
H("3  组件对比分析")
P(f"（1）小覆盖区间：高选择性组件已具优势。覆盖分数 0.0001 时，传统组件 ΔT = {trad001t:.4f} ℃（全部来自碳减排），"
  f"高选择性组件 ΔT = {hr001t:.4f} ℃（反射 {hr001[0]:.4f} ℃ + 碳减排 {hr001[1]:.4f} ℃），"
  f"为前者的 {hr001_ratio:.2f} 倍。尽管其转化效率低 3 个百分点，反射效应已足以弥补并反超。")
P(f"（2）中覆盖区间：差距扩大。覆盖分数 0.01 时，传统组件 ΔT = {trad01t:.4f} ℃，"
  f"高选择性组件 ΔT = {hr01t:.4f} ℃，为前者的 {hr01_ratio:.2f} 倍；此时反射分量占比已达 {hr01_rect:.1f}%。")
hr01_big = calc(0.1, MATS["高选择性增透增反组件"])
hr01_big_t = -(hr01_big[0] + hr01_big[1])
P(f"（3）大覆盖区间：高选择性组件优势显著且持续扩大。覆盖分数 0.1 时，传统组件 ΔT 仍为 {trad_max:.4f} ℃（已饱和），"
  f"高选择性组件 ΔT = {hr01_big_t:.4f} ℃，为前者的 {hr01_big_t/abs(trad_max):.2f} 倍；"
  f"其中反射分量 {hr01_big[0]:.4f} ℃，占其总降温的 {hr01_big[0]/hr01_big_t*100:.1f}%。")
P("机理：传统组件反照率（0.16）低于陆地下垫面（0.35），反射项恒为零，降温完全依赖碳减排，"
  "因而受碳减排上限的硬约束；高选择性组件反照率（0.60）高于下垫面，反射项随覆盖面积线性增长、不受该上限约束，"
  "在规模化部署时成为主导降温机制。")

# ---------- 4 阈值分析 ----------
H("4  阈值分析")
P("图 2 给出平衡降温随铺设面积变化的响应曲线（对数坐标），可识别两类阈值：")
doc.add_picture("fig2_threshold_sw.png", width=Cm(15.0))
CAP("图 2  平衡降温-铺设面积响应曲线与碳减排饱和阈值")

H("4.1  碳减排饱和阈值", 2)
P(f"当 min(f/f₂₀₀, 1.3) 达到上限 1.3 时，碳减排降温封顶：传统组件 {trad_max:.4f} ℃、"
  f"高选择性组件 {C_CARBON*0.20*1.3:.4f} ℃，与材料效率成正比、与覆盖面积无关。"
  f"该阈值对应覆盖分数 {F_SAT:.5f}，即 {F_SAT*EARTH_KM2/1e4:,.0f} 万km²。"
  "超过该阈值后继续增加铺设面积，碳减排不再贡献任何额外降温——表 1 中传统组件 0.01 与 0.1 两档结果完全相同"
  f"（均为 {trad_max:.4f} ℃）即由此导致，属无效投入。")

H("4.2  反射主导阈值", 2)
P(f"对高选择性组件，反射分量随面积线性增长，当覆盖分数达到 {F_SRM_DOM:.5f}"
  f"（{F_SRM_DOM*EARTH_KM2/1e4:,.0f} 万km²）时，反射降温（{LAMBDA*(S0/4)*0.25*DERATE*F_SRM_DOM:.4f} ℃）"
  f"超过已饱和的碳减排降温（{C_CARBON*0.20*1.3:.4f} ℃），反射效应正式成为主导机制；"
  f"至覆盖分数 0.1 时反射占比已达 {hr01_big[0]/hr01_big_t*100:.1f}%。")

H("4.3  边际效益递减", 2)
P(f"单位面积降温效率（每万km²）：传统组件在饱和前为 {per_wan(SLOPE_TR)*1e4:.2f}×10⁻⁴ ℃/万km²，饱和后降为零；"
  f"高选择性组件饱和前为 {per_wan(SLOPE_HR)*1e4:.2f}×10⁻⁴ ℃/万km²，饱和后仅剩反射增益 "
  f"{per_wan(SLOPE_HR_AF)*1e4:.2f}×10⁻⁴ ℃/万km²，为饱和前的 {SLOPE_HR_AF/SLOPE_HR*100:.0f}%。"
  "即高选择性组件在越过碳减排饱和点后进入“效率下降但仍持续有效”的区间，是否继续扩建取决于成本约束与温控目标强度。")

# ---------- 5 最佳覆盖面积 ----------
H("5  不同材料的最佳地表覆盖面积建议")
P("综合上述阈值，按“效益/成本”原则给出两种材料的推荐覆盖规模：")
TABLE(["材料类型", "最佳覆盖面积", "推荐依据", "超出后的后果"],
      [["传统组件",
        f"{F_SAT*EARTH_KM2/1e4:,.0f} 万km²（f ≈ {F_SAT:.5f}）",
        f"达到碳减排饱和点，ΔT = {trad_max:.4f} ℃，单位面积效益最高",
        "降温不再增长，仅增加建设与占地成本"],
       ["高选择性增透增反组件",
        f"两阶段：第一阶段 {F_SAT*EARTH_KM2/1e4:,.0f} 万km²；"
        f"\n第二阶段视目标扩展至 {F_SRM_DOM*EARTH_KM2/1e4:,.0f} 万km² 以上",
        f"第一阶段取得双重效应满额（ΔT = {hr01t:.4f} ℃）；\n第二阶段反射接续贡献、突破碳减排上限",
        f"第二阶段边际效率降至 {SLOPE_HR_AF/SLOPE_HR*100:.0f}%，需权衡成本与温控目标"]],
      widths=[3.4, 4.6, 4.4, 3.4])
need_09 = (0.9 - C_CARBON * 0.20 * 1.3) / (LAMBDA * (S0 / 4) * 0.25 * DERATE)
P(f"进一步地，若以额外抵消 0.9 ℃ 升温为目标，按饱和后的反射边际效率估算，高选择性组件需铺设约 "
  f"{need_09*EARTH_KM2/1e4:,.0f} 万km²（f ≈ {need_09:.4f}）；而传统组件最大降温仅 {trad_max:.4f} ℃，"
  "无论铺设多大面积均无法达到，这是高选择性组件作为 SRM 技术路径的必要性所在。")


# ---------- 6 成本-效益分析框架（独立模块，置于结论之前） ----------
from econ_chapter import add_chapter6


def PAR(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    r.italic = True


add_chapter6(doc, H, P, CAP, TABLE, PAR)

# ---------- 7 结论 ----------
H("7  结论")
for i, t in enumerate([
    f"光伏降温呈一阶动力学响应（τ ≈ {TAU:.2f} 年），约 10 年完成 96% 的响应，100 年达到平衡。",
    f"碳减排降温存在硬上限（传统 {trad_max:.4f} ℃、高选择性 {C_CARBON*0.20*1.3:.4f} ℃），"
    f"对应覆盖分数 {F_SAT:.5f}（{F_SAT*EARTH_KM2/1e4:,.0f} 万km²）。",
    f"高选择性组件在各覆盖规模下均优于传统组件（0.0001 时 {hr001_ratio:.2f} 倍，0.01 时 {hr01_ratio:.2f} 倍，"
    f"0.1 时 {hr01_big_t/abs(trad_max):.2f} 倍），差距随规模扩大而增加。",
    f"反射效应在覆盖分数 {F_SRM_DOM:.5f}（{F_SRM_DOM*EARTH_KM2/1e4:,.0f} 万km²）后成为高选择性组件的主导机制，"
    f"覆盖分数 0.1 时反射贡献占 {hr01_big[0]/hr01_big_t*100:.0f}%。",
    f"最佳覆盖面积：传统组件 {F_SAT*EARTH_KM2/1e4:,.0f} 万km² 即达饱和；高选择性组件第一阶段 "
    f"{F_SAT*EARTH_KM2/1e4:,.0f} 万km²，面向温控目标可继续扩展，反射效应不受碳减排上限约束。",
], 1):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(24)
    r = p.add_run(f"（{i}）{t}")
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    r.font.size = Pt(12)

P("说明：本文计算式（λ=0.81 K/(W/m²)、C_carbon=1.4 ℃/单位效率、反射折减 0.55）与软件系统完全一致，"
  "仿真输出的平衡降温与系统界面显示值逐位相同，可直接互为验证。")

doc.save(r"D:\华能\光伏地表覆盖分数-全球温度响应仿真分析_软件口径版v2.docx")
print("DOCX SAVED (软件口径版)")
