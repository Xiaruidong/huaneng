# -*- coding: utf-8 -*-
"""向两个数据集 Excel 追加时序数据 sheet（数据源：_pvdata 本地官方原始文件 + 调研结论值）"""
import sys, os, csv
XLSX_SKILL_DIR = r"C:\Users\13223\.zcode\cli\plugins\cache\zcode-plugins-official\spreadsheets\0.2.10\skills\xlsx"
for sub in [XLSX_SKILL_DIR, os.path.join(XLSX_SKILL_DIR, "templates")]:
    if sub not in sys.path:
        sys.path.insert(0, sub)
from base import *  # noqa
from openpyxl import load_workbook
from openpyxl.styles import Alignment

PV = r"D:\vue_project\huaneng2\_pvdata"
OUT_DIR = r"D:\华能"
F1 = os.path.join(OUT_DIR, "光伏发电碳排放核算基础数据库_数据集.xlsx")
F2 = os.path.join(OUT_DIR, "光伏发电反射量化基础数据库_数据集.xlsx")


def write_sheet(wb, name, title, headers, rows, num_cols=()):
    ws = wb.create_sheet()
    ws.title = name
    last_col = len(headers) + 1
    setup_sheet(ws, title=title, last_col=last_col)
    for ci, h in enumerate(headers, start=2):
        ws.cell(row=4, column=ci, value=h)
    style_header_row(ws, row_num=4, col_start=2, col_end=last_col)
    for i, row in enumerate(rows):
        rn = 5 + i
        for ci, v in enumerate(row, start=2):
            ws.cell(row=rn, column=ci, value=v)
        style_data_row(ws, row_num=rn, col_start=2, col_end=last_col, row_index=i)
        for k in num_cols:
            c = ws.cell(row=rn, column=1 + k)
            c.alignment = Alignment(horizontal='right', vertical='center', wrap_text=False)
            if isinstance(c.value, (int, float)):
                c.number_format = '0.####'
    ws.freeze_panes = 'B5'
    auto_fit_columns(ws, min_width=8, max_width=40, header_row=4, data_start_row=5)
    auto_fit_row_heights(ws, header_row=4, data_start_row=5)


def note_row(ws, row, text, span=8):
    c = ws.cell(row=row, column=2, value=text)
    c.font = font_caption()
    c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=1 + span)
    ws.row_dimensions[row].height = 28


# ---------- 读本地原始序列 ----------
def load_owid(fname, code):
    out = {}
    with open(os.path.join(PV, fname), encoding='utf-8-sig') as f:
        for r in csv.reader(f):
            if len(r) >= 4 and r[1] == code and r[2].isdigit():
                try:
                    out[int(r[2])] = float(r[3])
                except ValueError:
                    pass
    return out

co2_cn = load_owid('annual-co2-emissions-per-country.csv', 'CHN')
co2_world = load_owid('annual-co2-emissions-per-country.csv', 'OWID_WRL')
co2_us = load_owid('annual-co2-emissions-per-country.csv', 'USA')
co2_eu = load_owid('annual-co2-emissions-per-country.csv', 'OWID_EU27')
co2_in = load_owid('annual-co2-emissions-per-country.csv', 'IND')
co2_jp = load_owid('annual-co2-emissions-per-country.csv', 'JPN')
pv_price = load_owid('solar-pv-prices.csv', 'OWID_WRL')
cap_cn = load_owid('solar_cap.csv', 'CHN')
cap_cn.update({2010: 0.8, 2011: 3.1})
cap_wd = load_owid('solar_cap.csv', 'OWID_WRL')

# owid_energy.csv: 发电量/占比/煤电
energy = {}
with open(os.path.join(PV, 'owid_energy.csv'), encoding='utf-8-sig', errors='replace') as f:
    rd = csv.reader(f)
    hdr = next(rd)
    ix = {h: i for i, h in enumerate(hdr)}
    for r in rd:
        if len(r) < 5 or not r[ix['year']].isdigit():
            continue
        key = (r[0], int(r[ix['year']]))
        d = {}
        for col in ['solar_electricity', 'solar_share_elec', 'coal_electricity', 'coal_share_elec', 'electricity_generation']:
            v = r[ix[col]] if col in ix else ''
            try:
                d[col] = float(v)
            except (ValueError, TypeError):
                pass
        energy[key] = d

# gistemp: 年度值在每行第14个字段(J-D)
gistemp = {}
with open(os.path.join(PV, 'gistemp.txt'), encoding='utf-8-sig') as f:
    for line in f:
        parts = line.split()
        if parts and parts[0].isdigit() and len(parts) >= 14:
            try:
                gistemp[int(parts[0])] = float(parts[13]) / 100.0
            except ValueError:
                pass

# Mauna Loa CO2
mlo = {}
with open(os.path.join(PV, 'co2_mlo.txt'), encoding='utf-8-sig') as f:
    for line in f:
        if line.startswith('#') or not line.strip():
            continue
        p = line.split()
        if len(p) >= 2 and p[0].isdigit():
            mlo[int(p[0])] = float(p[1])

# HadSST
hadsst = {}
with open(os.path.join(PV, 'hadsst_annual.csv'), encoding='utf-8-sig') as f:
    rd = csv.reader(f)
    next(rd)
    for r in rd:
        if len(r) >= 2 and r[0].isdigit():
            hadsst[int(r[0])] = float(r[1])

# NSIDC 9月海冰
nsidc = {}
with open(os.path.join(PV, 'nsidc_sep.csv'), encoding='utf-8-sig') as f:
    rd = csv.reader(f)
    next(rd)
    for r in rd:
        if len(r) >= 5 and r[0].isdigit():
            nsidc[int(r[0])] = float(r[4])

print('series lens:', len(co2_cn), len(co2_world), len(pv_price), len(cap_cn), len(cap_wd),
      len(gistemp), len(mlo), len(hadsst), len(nsidc))

# =====================================================================
# 工作簿1：碳排放核算 —— 追加时序 sheet
# =====================================================================
wb1 = load_workbook(F1)
for _n in [s for s in wb1.sheetnames if s.startswith('T')]:
    del wb1[_n]

rows = [[y, round(co2_cn[y] / 1e6), round(co2_world[y] / 1e6),
         round(co2_cn[y] / co2_world[y] * 100, 1) if y in co2_world else None, 'Global Carbon Budget 2026口径(化石+水泥)']
        for y in range(1990, 2025) if y in co2_cn and y in co2_world]
write_sheet(wb1, "T1_中国与全球CO2排放", "中国与全球 CO₂ 排放总量（1990–2024）",
            ["年份", "中国 (Mt CO2)", "全球 (Mt CO2)", "中国占全球 (%)", "口径/来源"], rows, num_cols=(2, 3, 4))
note_row(wb1["T1_中国与全球CO2排放"], 5 + len(rows) + 2,
         "来源：Our World in Data / Global Carbon Budget，https://ourworldindata.org/grapher/annual-co2-emissions-per-country.csv；交叉源：CEADs(ceads.net.cn)、EDGAR、Carbon Monitor(2019起近实时)")

rows = [[y, round(co2_cn[y] / 1e6), round(co2_us[y] / 1e6), round(co2_eu[y] / 1e6) if y in co2_eu else None,
         round(co2_in[y] / 1e6), round(co2_jp[y] / 1e6)] for y in range(1990, 2025) if y in co2_cn]
write_sheet(wb1, "T2_主要国家CO2排放", "主要国家 CO₂ 排放（1990–2024，Mt CO₂）",
            ["年份", "中国", "美国", "欧盟27", "印度", "日本"], rows, num_cols=(2, 3, 4, 5, 6))
note_row(wb1["T2_主要国家CO2排放"], 5 + len(rows) + 2, "来源：OWID / Global Carbon Budget（同T1）")

rows = [
    [2015, 0.6101, None, "发改委气候〔2015〕旧核算指南长期沿用"],
    [2019, 0.5810, None, "2022年4月更新(替代0.6101)"],
    [2021, 0.5568, 0.5942, "生态环境部公告2024年第12号"],
    [2022, 0.5366, 0.5856, "生态环境部/国家统计局公告(2024-12-26)"],
    [2023, 0.5306, 0.6096, "生态环境部公告2025年第47号"],
    [2023, None, None, "电力碳足迹因子(生命周期口径)2023年0.6205 → 2024年0.5777 kgCO2e/kWh，与平均因子口径不可混用"],
]
write_sheet(wb1, "T3_电网因子历年", "全国电力平均 CO₂ 排放因子历年（kg CO₂/kWh）",
            ["数据年份", "全国电力平均因子", "不含市场化交易非化石电量", "发布文号/备注"], rows, num_cols=(2, 3))

years = sorted(set(list(cap_cn.keys()) + list(cap_wd.keys())))
years = [y for y in years if 2000 <= y <= 2025]
rows = []
prev_cn = prev_wd = None
for y in years:
    c, w = cap_cn.get(y), cap_wd.get(y)
    add_cn = round(c - prev_cn, 1) if c is not None and prev_cn is not None else None
    add_wd = round(w - prev_wd, 1) if w is not None and prev_wd is not None else None
    if c is not None or w is not None:
        rows.append([y, round(c, 1) if c else None, add_cn, round(w, 1) if w else None, add_wd])
    prev_cn = c if c is not None else prev_cn
    prev_wd = w if w is not None else prev_wd
write_sheet(wb1, "T4_光伏装机容量", "光伏累计装机与年新增（GW，2000–2025）",
            ["年份", "中国累计 (GW)", "中国新增 (GW)", "全球累计 (GW)", "全球新增 (GW)"], rows, num_cols=(2, 3, 4, 5))
note_row(wb1["T4_光伏装机容量"], 5 + len(rows) + 2,
         "来源：OWID/IRENA(https://ourworldindata.org/grapher/installed-solar-pv-capacity.csv)；中国2010-2011为国家能源局公报值补齐；2023后NEA(DC口径)与IRENA(部分AC)存在差异")

rows = []
for y in range(2010, 2026):
    cn, wd = energy.get(('China', y), {}), energy.get(('World', y), {})
    rows.append([y,
                 round(cn.get('solar_electricity'), 1) if 'solar_electricity' in cn else None,
                 round(cn.get('solar_share_elec'), 2) if 'solar_share_elec' in cn else None,
                 round(wd.get('solar_electricity'), 1) if 'solar_electricity' in wd else None,
                 round(wd.get('solar_share_elec'), 2) if 'solar_share_elec' in wd else None])
write_sheet(wb1, "T5_光伏发电量与占比", "光伏发电量与占总发电量比例（Ember，2010–2025）",
            ["年份", "中国发电量 (TWh)", "中国占比 (%)", "全球发电量 (TWh)", "全球占比 (%)"], rows, num_cols=(2, 3, 4, 5))
note_row(wb1["T5_光伏发电量与占比"], 5 + len(rows) + 2,
         "来源：Ember(经OWID整理)；国家统计局2023年光伏发电583.3 TWh与Ember一致")

rows = []
for y in range(1975, 2026):
    if y in pv_price:
        rows.append([y, round(pv_price[y], 3)])
lcoe = {2010: 0.417, 2011: 0.355, 2012: 0.286, 2013: 0.224, 2014: 0.196, 2015: 0.151, 2016: 0.130,
        2017: 0.109, 2018: 0.094, 2019: 0.082, 2020: 0.069, 2021: 0.055, 2022: 0.049, 2023: 0.044, 2024: 0.043}
perc_eff = {2018: 21.8, 2020: 22.8, 2021: 23.1, 2023: 23.4, 2024: 23.5}
si_energy = {2010: 180, 2020: 66.5, 2021: 63, 2023: 57, 2024: 54.5}
extra_rows = [["LCOE全球加权平均(公用事业级)", y, lcoe[y], "$/kWh", "IRENA Renewable Power Generation Costs"] for y in sorted(lcoe)]
extra_rows += [["p型PERC单晶电池平均效率", y, perc_eff[y], "%", "CPIA中国光伏产业发展路线图历年版"] for y in sorted(perc_eff)]
extra_rows += [["多晶硅综合电耗", y, si_energy[y], "kWh/kg-Si", "CPIA路线图历年版"] for y in sorted(si_energy)]
extra_rows += [["n型TOPCon电池效率(2024)", 2024, 25.0, "%", "CPIA 2024版路线图"],
               ["HJT电池效率(2024)", 2024, 25.2, "%", "CPIA 2024版路线图"]]
rows = [["光伏组件单价", y, v, "$/W", "OWID/IRENA(https://ourworldindata.org/grapher/solar-pv-prices.csv)"] for y, v in rows]
write_sheet(wb1, "T6_成本与效率演进", "光伏成本与技术指标演进",
            ["指标", "年份", "数值", "单位", "来源"], rows + extra_rows, num_cols=(3,))

rows = []
for y in range(2010, 2026):
    cn = energy.get(('China', y), {})
    rows.append([y,
                 round(cn.get('coal_share_elec'), 1) if 'coal_share_elec' in cn else None,
                 round(cn.get('coal_electricity')) if 'coal_electricity' in cn else None,
                 round(cn.get('electricity_generation')) if 'electricity_generation' in cn else None])
cm = {2019: 47.4, 2020: 46.3, 2021: 48.5, 2022: 47.9, 2023: 50.0, 2024: 50.0}
for i, r in enumerate(rows):
    y = r[0]
    r.append(cm.get(y))
    r.append("Carbon Monitor Power分部门(2023-2024为约值)")
write_sheet(wb1, "T7_中国电力结构与排放", "中国煤电占比、发电量与电力 CO₂（2010–2025）",
            ["年份", "煤电占比 (%)", "煤电发电量 (TWh)", "总发电量 (TWh)", "电力CO2 (亿t)", "电力CO2来源"], rows, num_cols=(2, 3, 4, 5))
note_row(wb1["T7_中国电力结构与排放"], 5 + len(rows) + 2,
         "占比/发电量：Ember(经OWID)；电力CO2：Carbon Monitor(carbonmonitor.org,2019起)；2010年前后完整序列可用CEADs省级分部门清单或'官方因子×发电量'自建")

# 更新 00_说明 索引
ws = wb1["00_说明"]
ws.cell(row=12, column=2, value="时序数据：T1 中国与全球CO2排放(1990-2024)｜T2 主要国家CO2｜T3 电网因子历年｜T4 光伏装机(2000-2025)｜T5 光伏发电量与占比｜T6 成本与效率演进｜T7 中国电力结构与排放")
ws.cell(row=12, column=2).font = font_body()
wb1.save(F1)
print("saved:", F1)

# =====================================================================
# 工作簿2：反射量化 —— 追加时序 sheet
# =====================================================================
wb2 = load_workbook(F2)
for _n in [s for s in wb2.sheetnames if s.startswith('T')]:
    del wb2[_n]

rows = [[y, round(v, 2)] for y, v in sorted(gistemp.items()) if y <= 2025]
write_sheet(wb2, "T1_全球温度距平", "全球陆海温度距平（NASA GISTEMP v4，1880–2025）",
            ["年份", "温度距平 (°C)"], rows, num_cols=(2,))
note_row(wb2["T1_全球温度距平"], 5 + len(rows) + 2,
         "基准期1951-1980；来源：https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.txt (J-D列)；2025为截至11月初步值；基准期与HadSST(1961-1990)不同，跨表比较需换算")

rows = [[y, round(v, 2)] for y, v in sorted(mlo.items())]
write_sheet(wb2, "T2_CO2浓度", "大气 CO₂ 浓度年均值（Mauna Loa，1959–2025）",
            ["年份", "CO2 (ppm)"], rows, num_cols=(2,))
note_row(wb2["T2_CO2浓度"], 5 + len(rows) + 2,
         "来源：NOAA GML，https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.txt；全球海表年平均口径低约2-3 ppm：https://gml.noaa.gov/ccgg/trends/global.html")

rows = [[y, round(v, 3)] for y, v in sorted(hadsst.items())]
write_sheet(wb2, "T3_海表温度距平", "全球海表温度距平（HadSST.4，1850–2025）",
            ["年份", "SST距平 (°C)"], rows, num_cols=(2,))
note_row(wb2["T3_海表温度距平"], 5 + len(rows) + 2,
         "60°S-60°N全海域，基准期1961-1990；来源：https://www.metoffice.gov.uk/hadobs/hadsst4/data/data/HadSST.4.2.0.0_annual_GLOBE.csv")

rows = [[y, round(v, 2)] for y, v in sorted(nsidc.items())]
write_sheet(wb2, "T4_北极海冰面积", "北半球 9 月海冰范围（NSIDC，1979–2025）",
            ["年份", "海冰范围 (百万km²)"], rows, num_cols=(2,))
note_row(wb2["T4_北极海冰面积"], 5 + len(rows) + 2,
         "来源：https://noaadata.apps.nsidc.org/NOAA/G02135/north/monthly/data/N_09_extent_v4.0.csv；趋势约-3.5%~-4%/十年(1979-2024)；2025起为NSIDC-0803初步口径")

rows = [
    ["行星反照率", "2001–2024", "约29.3% → <28.7%", "地球持续'变暗'；北半球暗化快于南半球(低云减少为主因)", "CERES EBAlbedo"],
    ["行星反照率", "2023", "1940年以来最低", "是2023年温度异常峰值主因之一", "Goessling et al. 2025, Science (10.1126/science.adq7280)"],
    ["地球能量不平衡EEI", "2005–2015均值", "+0.5 ± 0.2 W/m²", "—", "von Schuckmann et al. 2023 ESSD"],
    ["地球能量不平衡EEI", "2013–2023均值", "约+1.3 W/m²", "近十年约+1.0±0.2", "CERES"],
    ["地球能量不平衡EEI", "趋势", "+0.76 W/m²/十年", "2000-2023 CERES期", "Loeb et al. 2024 (PMC11671437)"],
    ["地球能量不平衡EEI", "2023", "约+1.8 W/m²", "约为模式预期两倍", "Mauritsen et al. 2025"],
]
write_sheet(wb2, "T5_反照率与能量不平衡", "行星反照率与地球能量不平衡趋势（研究结论值）",
            ["指标", "时段/年份", "数值", "结论", "来源"], rows)
note_row(wb2["T5_反照率与能量不平衡"], 5 + len(rows) + 2,
         "逐年反照率/EEI序列可由 CERES EBAF 产品自行计算：https://ceres.larc.nasa.gov/data/#ebaf-levelb3")

rows = [
    ["变暗期", "1960s–2005", "-6.4 ~ -8.6 W/m²/十年", "站点观测", "Wang et al. 2022 (S0169809521005470)"],
    ["变暗期", "1961–2000", "约-2.3 W/m²/十年", "Tang et al.", "同上引"],
    ["转折点", "约2005年", "由暗转亮", "空气质量改善驱动", "Li et al. 2022 (Frontiers)"],
    ["变亮期", "2005后", "+2.5 ~ +5.9 W/m²/十年", "东部2010-2018达+9.8,回到1970s水平", "Li et al. 2022"],
    ["长期合成(1970-2015)", "整体", "-1.1 W/m²/十年", "1970-1992段-2.8/十年", "Hou et al. 2020 (PMC7663171)"],
    ["中国NDVI植被", "1982–2022", "57%像元变绿/27%稳定/16%变褐", "与三北防护林/退耕还林及CO2施肥相关", "Zheng et al. 2024; PKU GIMMS NDVI v1.2 (ESSD 15:2365)"],
]
write_sheet(wb2, "T6_中国辐射与植被趋势", "中国地表太阳辐射 dimming/brightening 与植被 NDVI 趋势",
            ["阶段/指标", "时段", "趋势值", "备注", "来源"], rows)

rows = [[y,
         round(energy.get(('World', y), {}).get('solar_electricity'), 1) if 'solar_electricity' in energy.get(('World', y), {}) else None,
         round(energy.get(('World', y), {}).get('solar_share_elec'), 2) if 'solar_share_elec' in energy.get(('World', y), {}) else None]
        for y in range(2010, 2026)]
write_sheet(wb2, "T7_全球太阳能发电", "全球太阳能发电量与占比（Ember，2010–2025）",
            ["年份", "发电量 (TWh)", "占全球发电量 (%)"], rows, num_cols=(2, 3))
note_row(wb2["T7_全球太阳能发电"], 5 + len(rows) + 2, "来源：Ember(经OWID energy dataset整理)")

ws = wb2["00_说明"]
ws.cell(row=12, column=2, value="时序数据：T1 全球温度距平(1880-2025)｜T2 CO2浓度(1959-2025)｜T3 海表温度(1850-2025)｜T4 北极海冰(1979-2025)｜T5 反照率与能量不平衡｜T6 中国辐射与植被趋势｜T7 全球太阳能发电")
ws.cell(row=12, column=2).font = font_body()
wb2.save(F2)
print("saved:", F2)
