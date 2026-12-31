# -*- coding: utf-8 -*-
"""生成两个数据库的 Excel 数据集：
1. 光伏发电碳排放核算基础数据库_数据集.xlsx
2. 光伏发电反射量化基础数据库_数据集.xlsx
"""
import sys, os
XLSX_SKILL_DIR = r"C:\Users\13223\.zcode\cli\plugins\cache\zcode-plugins-official\spreadsheets\0.2.10\skills\xlsx"
for sub in [XLSX_SKILL_DIR, os.path.join(XLSX_SKILL_DIR, "templates")]:
    if sub not in sys.path:
        sys.path.insert(0, sub)
from base import *  # noqa
from openpyxl import Workbook
from openpyxl.styles import Alignment

OUT_DIR = r"D:\华能"
os.makedirs(OUT_DIR, exist_ok=True)


def write_sheet(wb, name, title, headers, rows, num_cols=(), first=False):
    """num_cols: 数值列的 1-based 索引（相对 headers）"""
    ws = wb.active if first else wb.create_sheet()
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
    return ws


# =====================================================================
# 工作簿 1：光伏发电碳排放核算基础数据库
# =====================================================================
wb1 = Workbook()

# -- 00 说明 --
ws = wb1.active
ws.title = "00_说明"
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 3
ws['B2'] = "光伏发电碳排放核算基础数据库 · 数据集"
ws['B2'].font = font_title()
info = [
    "用途：支撑《光伏发电碳排放碳排放核算基础数据库及配套软件》建设，数据可直接导入 MySQL（表结构见 db_docs/碳排放核算库_数据清单与表设计.md）。",
    "调研时间：2026-12；数据来源以官方公告（生态环境部/国家气候战略中心）、IEA PVPS、NREL、CPIA 为主，国际机构（UNECE、EU JRC、DEFRA、EPA、CEA）为辅。",
    "重要口径提示：'电力平均排放因子'用于范围二核算；'碳足迹因子'为生命周期口径；'OM/BM基准线'用于CCER减排量；三者不可混用。",
    "sheet 索引：01 生命周期排放因子｜02 电网排放因子(全国/区域/省级)｜03 电网基准线OM/BM｜04 制造环节能耗与辅材｜05 BOS与电站类型｜06 核算参数｜07 对比基准与各国电网｜08 运输运维与回收｜09 标准与政策｜10 数据源清单",
]
for i, t in enumerate(info):
    c = ws.cell(row=4 + i * 2, column=2, value=t)
    c.font = font_body()
    c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells(start_row=4 + i * 2, start_column=2, end_row=5 + i * 2, end_column=8)
    ws.row_dimensions[4 + i * 2].height = 30

# -- 01 生命周期排放因子 --
rows = [
    ["PERC", "晶硅", 17.1, None, 17.1, "gCO2eq/kWh", "全生命周期", "欧洲", "大型地面电站+单轴跟踪", 2024, "IEA PVPS T12-26"],
    ["全部光伏", "—", 25.2, 43.6, 35, "gCO2eq/kWh", "全生命周期", "欧洲", "电站情景", 2023, "IEA PVPS Task 12 Fact Sheet 2023"],
    ["现代大型地面光伏", "晶硅", 20, 40, 30, "gCO2eq/kWh", "全生命周期", "美国", "地面电站", 2024, "NREL/TP-6A20-87372"],
    ["晶硅(经典值)", "晶硅", 30, 37, 33, "gCO2eq/kWh", "全生命周期", "欧洲", "mono/poly", 2015, "IEA PVPS T12-04"],
    ["晶硅(NREL协调化)", "晶硅", 45, 50, 47, "gCO2eq/kWh", "全生命周期(协调化)", "美国", "—", 2012, "NREL 56487 / Hsu et al."],
    ["中国制造(煤电背景)", "晶硅", 50, 80, 65, "gCO2eq/kWh", "全生命周期", "中国", "—", None, "NREL 协调化研究背景"],
    ["屋顶系统典型", "晶硅", None, None, 36, "gCO2eq/kWh", "全生命周期", "欧洲", "屋顶", 2023, "IEA PVPS Fact Sheet"],
    ["TOPCon", "晶硅", None, None, None, "较PERC低约6.5%", "气候变化影响/W", "—", "效率25% vs PERC 23.5%", 2023, "LCA研究(vzkoo摘要)"],
    ["HJT(低碳产品)", "晶硅", None, None, 285, "kgCO2eq/kWp", "组件制造", "中国", "低温工艺<200°C", 2025, "阿特斯HJT技术白皮书"],
    ["CdTe薄膜", "薄膜", 11.9, 16.6, 14, "gCO2eq/kWh", "全生命周期", "美国制造", "清洁能源制造时9.6-11.5", 2020, "First Solar同行评审"],
    ["CdTe薄膜(高辐照电站)", "薄膜", None, None, 17, "gCO2eq/kWh", "全生命周期", "—", "高辐照地面电站", 2021, "Peters & Sinha IEEE PVSC"],
    ["CIGS薄膜", "薄膜", 20, 45, 30, "gCO2eq/kWh", "全生命周期(建议入库值)", "—", "中等辐照、当前产线", 2023, "IEA PVPS T12 Fact Sheet+Kim 2012协调化交叉验证"],
    ["钙钛矿叠层", "叠层", None, None, 10.7, "gCO2eq/kWh", "全生命周期", "—", "EPBT 0.35年", 2020, "Tian et al. PMC7399695"],
    ["钙钛矿单结(实验室)", "叠层", None, None, 181.5, "gCO2eq/kWh", "实验室口径(偏高)", "—", "EPBT 0.97年", None, "Rao et al."],
    ["钙钛矿2050展望-叠层", "叠层", 8, 10, 9, "gCO2eq/kWh", "展望值", "—", "—", 2024, "van der Hulst PMC11167636"],
    ["钙钛矿2050展望-单结", "叠层", 11, 13, 12, "gCO2eq/kWh", "展望值", "—", "—", 2024, "van der Hulst PMC11167636"],
    ["水面光伏FPV", "—", None, None, 50, "gCO2eq/kWh", "全生命周期", "—", "首个运行电站LCI；浮体增量被水面冷却增发抵消", 2024, "IEA PVPS T12-29"],
    ["水面光伏(泰国150MW)", "—", None, None, 73, "gCO2eq/kWh", "全生命周期", "泰国", "—", 2021, "Clemons et al. Renew. Energy"],
    ["BIPV屋顶", "—", None, None, 36, "gCO2eq/kWh", "全生命周期", "欧洲", "最优朝向屋顶；立面更高", 2023, "Virtuani et al."],
    ["BIPV幕墙替代", "—", None, None, None, "较BAPV再降最多30%", "含建材抵扣", "欧洲", "替代传统幕墙材料", 2023, "Amoruso 2023 MDPI"],
    ["BIPV玻璃-玻璃立面", "—", None, None, 250, "kgCO2e/m²", "隐含碳", "欧洲", "c-Si 玻璃-玻璃立面", None, "IEA PVPS Task 15 转引"],
    ["光伏(UNECE区间)", "—", 8.0, 83, None, "gCO2eq/kWh", "全生命周期", "欧洲", "含各技术；CSP 27-122", 2021, "UNECE LCA报告"],
    ["光伏(欧盟PEF/JRC)", "—", 10.8, 44, None, "gCO2e/kWh", "PEF口径(1kWh DC)", "欧盟", "最优10.8；煤电制造电网偏高端44", 2025, "EU JRC141275"],
    ["光伏(印度文献)", "—", 14, 73, None, "gCO2e/kWh", "近年含退役场景", "印度", "早期文献29-671；地面电站综述98.3-149.3", 2021, "Prabhu PMC8449223"],
    ["光伏(日本)", "晶硅", 40, 60, None, "gCO2/kWh", "全生命周期", "日本", "辐照1000-1400 kWh/m²/yr；协调化后43-45", None, "NEDO研究(二手引述)"],
    ["光伏(ecoinvent 3.9)", "晶硅", None, None, 90.3, "gCO2e/kWh", "全生命周期", "RoW", "3kWp斜屋顶单晶；面板2719.51 kgCO2e/3kWp", 2024, "Khan et al.(引ecoinvent v3.9)"],
    ["mono-Si组件(EPD Italy)", "晶硅", 400, 700, None, "kgCO2e/kWp", "组件(EPD证书)", "意大利", "Risen/Chint/DMEGC证书", 2023, "EPD Italy"],
    ["单晶vs多晶", "晶硅", None, None, None, "单晶略高但度电更低", "组件", "—", "单晶效率高", 2023, "德勤光伏碳足迹报告"],
    ["晶澳实例 JAM72S30/MR", "晶硅", None, None, 480.99, "kgCO2e/块", "组件碳足迹", "中国", "~620W单玻", 2024, "晶澳产品碳足迹报告"],
]
write_sheet(wb1, "01_生命周期排放因子", "光伏全生命周期碳排放因子（按技术路线）",
            ["技术路线", "类别", "下限", "上限", "典型值", "单位", "口径", "地区/制造地", "电站类型/备注", "数据年份", "来源"],
            rows, num_cols=(3, 4, 5))

# -- 02 电网排放因子 --
rows = [
    ["全国", "全国平均", 0.5306, "kgCO2/kWh", 2023, "生态环境部 国家统计局公告〔2025〕47号"],
    ["全国", "全国平均(不含市场化交易非化石电量)", 0.6096, "kgCO2/kWh", 2023, "同上"],
    ["全国", "化石能源电力", 0.8273, "kgCO2/kWh", 2023, "生态环境部(2022年0.8325)"],
    ["全国", "电力碳足迹因子(含上游,生命周期)", 0.5777, "kgCO2e/kWh", 2024, "生态环境部公告2025.10(初值0.6205修正为0.5777)"],
    ["全国", "全国平均(历年对照)", 0.5366, "kgCO2/kWh", 2022, "生态环境部2022年因子公告"],
    ["区域", "华北", 0.6361, "kgCO2/kWh", 2023, "公告〔2025〕47号"],
    ["区域", "东北", 0.5122, "kgCO2/kWh", 2023, "同上"],
    ["区域", "华东", 0.5500, "kgCO2/kWh", 2023, "同上"],
    ["区域", "华中", 0.5271, "kgCO2/kWh", 2023, "同上"],
    ["区域", "西北", 0.5543, "kgCO2/kWh", 2023, "同上"],
    ["区域", "南方", 0.4042, "kgCO2/kWh", 2023, "同上"],
    ["区域", "西南", 0.2472, "kgCO2/kWh", 2023, "同上"],
    ["省级", "北京", 0.5554, "kgCO2/kWh", 2023, "公告〔2025〕47号附件(共30省,不含西藏)"],
    ["省级", "天津", 0.6796, "kgCO2/kWh", 2023, "同上"],
    ["省级", "河北", 0.6516, "kgCO2/kWh", 2023, "同上"],
    ["省级", "山西", 0.6634, "kgCO2/kWh", 2023, "同上"],
    ["省级", "内蒙古", 0.6479, "kgCO2/kWh", 2023, "同上"],
    ["省级", "辽宁", 0.4878, "kgCO2/kWh", 2023, "同上"],
    ["省级", "吉林", 0.4671, "kgCO2/kWh", 2023, "同上"],
    ["省级", "黑龙江", 0.5229, "kgCO2/kWh", 2023, "同上"],
    ["省级", "上海", 0.5737, "kgCO2/kWh", 2023, "同上"],
    ["省级", "江苏", 0.5827, "kgCO2/kWh", 2023, "同上"],
    ["省级", "浙江", 0.4974, "kgCO2/kWh", 2023, "同上"],
    ["省级", "安徽", 0.6553, "kgCO2/kWh", 2023, "同上"],
    ["省级", "福建", 0.4211, "kgCO2/kWh", 2023, "同上"],
    ["省级", "江西", 0.5836, "kgCO2/kWh", 2023, "同上"],
    ["省级", "山东", 0.6191, "kgCO2/kWh", 2023, "同上"],
    ["省级", "河南", 0.5897, "kgCO2/kWh", 2023, "同上"],
    ["省级", "湖北", 0.4044, "kgCO2/kWh", 2023, "同上"],
    ["省级", "湖南", 0.4976, "kgCO2/kWh", 2023, "同上"],
    ["省级", "广东", 0.4419, "kgCO2/kWh", 2023, "同上"],
    ["省级", "广西", 0.4476, "kgCO2/kWh", 2023, "同上"],
    ["省级", "海南", 0.3648, "kgCO2/kWh", 2023, "同上"],
    ["省级", "重庆", 0.5581, "kgCO2/kWh", 2023, "同上"],
    ["省级", "四川", 0.1564, "kgCO2/kWh", 2023, "同上"],
    ["省级", "贵州", 0.5683, "kgCO2/kWh", 2023, "同上"],
    ["省级", "云南", 0.1333, "kgCO2/kWh", 2023, "同上"],
    ["省级", "陕西", 0.6335, "kgCO2/kWh", 2023, "同上"],
    ["省级", "甘肃", 0.4471, "kgCO2/kWh", 2023, "同上"],
    ["省级", "青海", 0.1796, "kgCO2/kWh", 2023, "同上"],
    ["省级", "宁夏", 0.6187, "kgCO2/kWh", 2023, "同上"],
    ["省级", "新疆", 0.6021, "kgCO2/kWh", 2023, "同上"],
]
write_sheet(wb1, "02_电网排放因子", "中国电力二氧化碳排放因子（2023，全国/区域/省级）",
            ["层级", "区域/省市", "因子值", "单位", "数据年份", "来源"],
            rows, num_cols=(3,))

# -- 03 基准线 OM/BM --
rows = [
    ["华北", 0.9531, 0.3095, "tCO2/MWh", "OM为2020-2022加权平均；BM基于截至2022年统计", 2024, "国家气候战略中心"],
    ["东北", 1.0368, 0.1184, "tCO2/MWh", "同上", 2024, "国家气候战略中心"],
    ["华东", 0.7782, 0.1951, "tCO2/MWh", "同上", 2024, "国家气候战略中心"],
    ["华中", 0.8597, 0.2726, "tCO2/MWh", "同上", 2024, "国家气候战略中心"],
    ["西北", 0.8990, 0.3441, "tCO2/MWh", "同上", 2024, "国家气候战略中心"],
    ["南方", 0.7906, 0.1816, "tCO2/MWh", "同上", 2024, "国家气候战略中心"],
    ["西南", 0.5909, 0.0603, "tCO2/MWh", "同上", 2024, "国家气候战略中心"],
    ["组合边际权重", 0.75, 0.25, "—", "CM = w_OM×OM + w_BM×BM（《电力系统排放因子计算工具》07.0版默认）", 2024, "CDM/CCER方法学"],
]
write_sheet(wb1, "03_电网基准线OM_BM", "2024年区域电网基准线排放因子（OM/BM）",
            ["电网", "OM", "BM", "单位", "备注", "年份", "来源"],
            rows, num_cols=(2, 3))

# -- 04 制造环节 --
rows = [
    ["硅料", "原材料碳排占比", 41, None, "%", "组件原材料碳排中硅料占比最大", 2023, "德勤《光伏组件碳足迹及低碳发展报告》"],
    ["制造整体", "原材料获取阶段占比", 81.98, None, "%", "占组件碳足迹", 2025, "生态环境部光伏组件碳足迹标准征求意见稿"],
    ["制造整体", "硅料+硅片占全生命周期", 40, None, "%(下限)", "40%以上", 2023, "德勤报告"],
    ["硅料", "综合电耗", 54.5, 57, "kWh/kg-Si", "54.5为2024值(还原电耗41.5)；57为2023行业均值", 2024, "CPIA中国光伏产业发展路线图2024-2025"],
    ["硅料", "综合能耗", 7.4, 6.8, "kgce/kg-Si", "2025年三氯氢硅法目标6.8；2035年5.5", 2024, "CPIA"],
    ["制造链", "电耗占比(硅料)", 50, 60, "%(每瓦折算)", "约0.2-0.3 kWh/W", 2024, "CPIA"],
    ["制造链", "电耗占比(拉棒)", 20, 30, "%", "—", 2024, "CPIA"],
    ["制造链", "电耗占比(切片/电池/组件)", 5, 10, "%", "各环节", 2024, "CPIA"],
    ["硅片", "厚度-PERC", 150, None, "μm", "—", 2024, "CPIA"],
    ["硅片", "厚度-TOPCon", 130, None, "μm", "—", 2024, "CPIA"],
    ["硅片", "厚度-HJT", 110, None, "μm", "—", 2024, "CPIA"],
    ["电池", "银浆-PERC(正银+背银)", 59, 25, "mg/片", "正银~59、背银~25；口径对比:PERC~80/TOPCon~120/HJT~165/P-IBC~80", 2023, "CPIA/内蒙古新能源网"],
    ["颗粒硅", "硅料环节减排", 13, None, "万tCO2/GW", "西门子法改颗粒硅-74%", 2023, "行业研报"],
    ["颗粒硅", "全链组件碳排降幅", 47.7, None, "%", "—", 2023, "行业研报"],
    ["辅材", "光伏玻璃", 0.85, 1.0, "kgCO2e/kg", "以生态环境部征求意见稿附录为准", None, "Ecoinvent/CLCD"],
    ["辅材", "原生铝", 11, 16, "kgCO2e/kg", "电解铝吨耗电约13500 kWh", None, "Ecoinvent/CLCD"],
    ["辅材", "再生铝", 0.5, 2.0, "kgCO2e/kg", "阿特斯报告:0.0222 tCO2eq/t废铝口径", 2024, "阿特斯产品碳足迹报告"],
    ["辅材", "钢材(支架)", 2.0, 2.5, "kgCO2e/kg", "—", None, "Ecoinvent/CLCD"],
    ["辅材", "EVA胶膜", 2.5, 3.0, "kgCO2e/kg", "—", None, "Ecoinvent/CLCD"],
    ["组件设计", "钢边框替代双玻铝框减碳", 10.19, None, "%(下限)", "N型全钢化单玻方案≥10.19%", 2023, "行业研报"],
]
write_sheet(wb1, "04_制造环节能耗与辅材", "制造环节能耗与辅材碳排放因子",
            ["环节/对象", "指标", "数值(低)", "数值(高)", "单位", "备注", "年份", "来源"],
            rows, num_cols=(3, 4))

# -- 05 BOS 与电站类型 --
rows = [
    ["BOS合计", 150, 400, 250, "kgCO2e/kW", "占系统5-15%", "ScienceDirect S2949821X26005983"],
    ["整套系统(地面)", None, None, 675, "kgCO2e/kW", "—", "RESNET 1550-2025"],
    ["整套系统(屋顶)", None, None, 1048, "kgCO2e/kWp", "—", "GreenCalculus"],
    ["逆变器", 150, 300, None, "kgCO2e/kW(逆变容量)", "含寿命期内一次更换", "行业研究"],
    ["电缆", None, None, 54.4, "kgCO2e/系统", "RESNET系统级口径", "RESNET 1550-2025"],
    ["跟踪vs固定", 10, 25, None, "%(发电量提升)", "度电碳足迹更低；增加电控/驱动部件制造碳排", "行业综述/IEA PVPS T12-26"],
    ["集中式vs分布式", None, None, None, "屋顶~36 g/kWh,地面大电站更低", "—", "IEA PVPS Fact Sheet"],
    ["辐照换算示例", None, None, 27.0, "gCO2e/kWh", "675 kgCO2e/kWp ÷ (1000h×25年)", "计算值"],
    ["辐照换算示例", None, None, 18.0, "gCO2e/kWh", "675 ÷ (1500h×25年)", "计算值"],
    ["辐照换算示例", None, None, 13.5, "gCO2e/kWh", "675 ÷ (2000h×25年)", "计算值"],
    ["辐照换算示例", None, None, 21.3, "gCO2e/kWh", "800 ÷ (1500h×25年)", "计算值"],
    ["辐照换算示例", None, None, 27.9, "gCO2e/kWh", "1048 ÷ (1500h×25年)", "计算值"],
]
write_sheet(wb1, "05_BOS与电站类型", "BOS 部件与电站类型差异",
            ["对象", "数值(低)", "数值(高)", "典型值", "单位", "备注", "来源"],
            rows, num_cols=(2, 3, 4))

# -- 06 核算参数 --
rows = [
    ["运行寿命", 25, 30, "年", "质保25年", "行业通行/IEC"],
    ["首年衰减-P型", 2, 3, "%(上限)", "≤2-3%", "组件质保口径"],
    ["首年衰减-N型", None, 1, "%(上限)", "≤1%", "组件质保口径"],
    ["25年线性衰减终值", 80, None, "%(下限)", "≥80%线性质保", "组件质保口径"],
    ["性能比PR(优质电站)", 80, 85, "%", "早年65-74%", "中国能源报"],
    ["利用小时数-一类资源区", 1600, 1800, "h/年", "1600-1800 kWh/kWp", "各省速查表/风能太阳能资源公报"],
    ["利用小时数-三类资源区", 1000, 1300, "h/年", "—", "同上"],
    ["运维环节排放占比", None, 1, "%(上限)", "≤1%；可按0.3-0.8 gCO2e/kWh估算", "UNECE 2021 / Hsu et al. 2012"],
]
write_sheet(wb1, "06_核算参数", "核算所需运行参数",
            ["参数", "下限", "上限", "单位", "备注", "来源"],
            rows, num_cols=(2, 3))

# -- 07 对比基准与各国电网 --
rows = [
    ["中国", "全国化石能源电力", 0.8273, "kgCO2/kWh", 2023, "生态环境部"],
    ["中国", "燃煤生命周期", 0.924, "kgCO2e/kWh", None, "通行口径(区间0.82-1.0)"],
    ["中国", "燃气生命周期", 0.450, "kgCO2e/kWh", None, "通行口径"],
    ["中国", "华能煤电实际", 0.800, "kgCO2/kWh", None, "中科大研究"],
    ["中国", "华能气电实际", 0.380, "kgCO2/kWh", None, "中科大研究"],
    ["全球", "煤电全球均值(IPCC)", 0.820, "kgCO2/kWh", 2013, "IPCC AR5"],
    ["中国案例", "新疆多晶硅光伏vs火电减排", 863, "gCO2eq/kWh", 2023, "自然资源学报(衰减率DR=1%；DR=3%时738)"],
    ["美国", "电网平均(eGRID2023)", 0.350, "kgCO2/kWh", 2023, "EPA eGRID(770.9 lb/MWh；27子区域约243-737+ lb/MWh)"],
    ["英国", "电网发电口径(DESNZ)", 0.19306, "kgCO2e/kWh", 2024, "DESNZ(含T&D约0.207；2026降至0.13096)"],
    ["印度", "电网加权平均(CEA v22.0)", 0.710, "tCO2/MWh", 2024, "CEA(FY2024-25；2023-24为727 g/kWh)"],
    ["法国", "电网因子(RTE)", 0.0217, "kgCO2/kWh", 2024, "RTE"],
    ["瑞典", "电网因子", 0.013, "kgCO2/kWh", 2023, "Ember"],
    ["德国", "电网因子", 0.365, "kgCO2e/kWh", 2023, "Ember(350-380)"],
    ["波兰", "电网因子", 0.630, "kgCO2e/kWh", 2023, "Ember(600-660)"],
    ["欧盟", "电网均值", 0.220, "kgCO2e/kWh", 2023, "Ember(210-230)"],
]
write_sheet(wb1, "07_对比基准与各国电网", "火电对比基准与主要国家电网排放因子",
            ["国家/地区", "口径", "数值", "单位", "年份", "来源"],
            rows, num_cols=(3,))

# -- 08 运输运维回收 --
rows = [
    ["运输", "海运集装箱船", 16.1, "gCO2e/t·km", "≈0.0161 kgCO2e/t·km", 2024, "DEFRA 2024(转载)"],
    ["运输", "铁路", 20, 30, "gCO2e/t·km", "量级排序:海运<铁路<公路", 2024, "DEFRA 2024汇总"],
    ["运输", "公路", 60, 120, "gCO2e/t·km", "—", 2024, "DEFRA 2024汇总"],
    ["运输", "中国公路货运", 113.4, None, "gCO2/t·km", "约为铁路8.4倍、水运13倍", 2019, "中国科学工程(SciEngine)"],
    ["运输", "液化气船", 49.5, None, "gCO2/t·km", "LINGTAN非公路因子", 2024, "lingtan.chinacsrmap.org"],
    ["运维", "运行期排放占比", 1, None, "%(上限)", "~99%排放集中于制造/建设；可按0.3-0.8 gCO2e/kWh估算", 2021, "UNECE/Hsu/NREL"],
    ["回收", "组件材料构成-玻璃", 70, None, "%", "铝~18%、EVA~5.1%", None, "热法回收现状综述"],
    ["回收", "玻璃回收率(热解法)", 91, None, "%", "—", 2025, "回收技术进展"],
    ["回收", "玻璃回收率(高压脉冲破碎)", 98, None, "%", "—", 2025, "回收技术进展"],
    ["回收", "综合物料回收率", 94, None, "%(下限)", "AI分选,年处理3000t", 2024, "中国环科院"],
    ["回收", "回收减排量", 5.41, None, "tCO2/t组件", "每全量回收1t退役组件", 2024, "煤田地质与勘探(PowerLab测算)"],
    ["回收", "钙钛矿回收情景-EPBT降幅", 72.6, None, "%", "GHG降幅71.2%", 2021, "Tian et al."],
]
write_sheet(wb1, "08_运输运维与回收", "运输、运维与报废回收环节",
            ["环节", "对象", "数值(低)", "数值(高)", "单位", "备注", "年份", "来源"],
            rows, num_cols=(3, 4))

# -- 09 标准与政策 --
rows = [
    ["标准", "ISO 14040:2006 / 14044:2006", "LCA原则框架与要求", "现行", None, "ISO"],
    ["标准", "GB/T 32150", "工业企业温室气体核算通则", "现行", None, "国家标准全文公开系统"],
    ["标准", "GB/T 33777", "光伏LCA相关", "需查原文", None, "openstd.samr.gov.cn"],
    ["标准", "NB/T 11905—2025", "光伏发电项目全生命周期碳排放量化方法", "2025-12-18发布/2026-06-18实施", "2026, 6, 18", "能源行业标准(重要)"],
    ["标准", "GB/T 31155-2014", "太阳能资源等级 总辐射", "现行", None, "国标"],
    ["标准", "生态环境部征求意见稿(2025.03)", "温室气体 产品碳足迹量化方法与要求 光伏组件", "征求意见", None, "生态环境部"],
    ["方法学", "CDM CM-001-V02", "可再生能源并网发电(>15MW)", "CCER沿用", None, "CDM/CCER"],
    ["方法学", "CCER-01-001-V01", "并网光热发电", "首批CCER(2023-10)", None, "ccer.cets.org.cn"],
    ["方法学", "CCER-01-002-V01", "并网海上风电", "首批CCER", None, "ccer.cets.org.cn"],
    ["政策", "绿证百问百答(2025版)", "绿证用于范围二抵扣与绿色电力消费证明", "现行", None, "国家能源局"],
    ["政策", "绿证核发和交易规则(2024-09)", "仅申领中国绿证,防重复计算", "现行", None, "国家能源局"],
    ["政策", "GHGP提示", "绿证与CCER不可双重主张", "指引", None, "WRI"],
    ["政策", "欧盟口径", "排除绿证抵扣电力间接排放,仅认可直连和PPA", "指引(2025-11答复)", None, "生态环境部答复"],
]
write_sheet(wb1, "09_标准与政策", "标准、方法学与政策口径",
            ["类型", "编号/名称", "内容", "状态", "实施日期", "发布机构"],
            rows)

# -- 10 数据源 --
rows = [
    ["IEA PVPS", "Task 12 Fact Sheet 2023(环境LCA)", "https://iea-pvps.org/wp-content/uploads/2024/05/Slides_IEA-PVPS-T12_Fact-Sheet-update-2023_v2.0.pdf"],
    ["IEA PVPS", "T12-26 PERC LCA", "https://iea-pvps.org/wp-content/uploads/2024/03/IEA-PVPS-T12-26-Report-LCA-PERC-technology-v21.pdf"],
    ["IEA PVPS", "T12-29 水面光伏碳足迹(2024)", "https://iea-pvps.org/wp-content/uploads/2024/07/IEA-PVPS-T12-29-2024-REPORT-Floating-PV-Carbon-Footprint.pdf"],
    ["IEA PVPS", "Task 12 LCI/LCA 2015", "https://iea-pvps.org/wp-content/uploads/2020/01/IEA-PVPS_Task_12_LCI_LCA.pdf"],
    ["IEA PVPS", "BIPV技术手册2025", "https://iea-pvps.org/wp-content/uploads/2025/02/Building-Integrated-Photovoltaics-Technical-Guidebook.pdf"],
    ["NREL", "87372 美国地面电站LCA 2024", "https://docs.nlr.gov/docs/fy24osti/87372.pdf"],
    ["NREL", "56487 晶硅协调化", "https://docs.nlr.gov/docs/fy13osti/56487.pdf"],
    ["生态环境部", "2023年电力排放因子公告〔2025〕47号", "https://www.mee.gov.cn/xxgk2018/xxgk/xxgk01/202512/t20251231_1139517.html"],
    ["生态环境部", "光伏组件碳足迹征求意见稿", "https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202503/W020250328550116656231.pdf"],
    ["国家气候战略中心", "2024区域电网基准线因子", "https://www.ccn.ac.cn/wp-content/uploads/2024年减排项目中国区域电网二氧化碳基准线排放因子.pdf"],
    ["CPIA", "中国光伏产业发展路线图2024-2025", "https://pdf.dfcfw.com/pdf/H3_AP202503131644327919_1.pdf"],
    ["NB/T 11905", "在线文本", "https://hbba.sacinfo.org.cn/portal/online/f3d4df2ff8dfa89aa3c46b013acf746260b0c1bd720eb85f7861637135fe0b21"],
    ["UNECE", "LCA报告2021", "https://unece.org/sites/default/files/2021-11/LCA_final.pdf"],
    ["EU JRC", "光伏碳足迹规则2025", "https://joint-research-centre.ec.europa.eu/jrc-news-and-updates/photovoltaic-panels-new-rules-assessment-carbon-footprint-2025-07-07_en"],
    ["EPA", "eGRID2023汇总表", "https://www.epa.gov/system/files/documents/2025-06/summary_tables_rev2.pdf"],
    ["DESNZ/DEFRA", "英国温室气体报告因子2024", "https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2024"],
    ["Ember", "欧洲电力评论2024", "https://ember-energy.org/app/uploads/2024/10/European-Electricity-Review-2024.pdf"],
    ["EPD Italy", "组件EPD证书库", "https://www.epditaly.it"],
    ["德勤", "光伏组件碳足迹及低碳发展报告", "https://www.cmes.org/library/recom/8703c264918a4668b543a46081732e4c.html"],
    ["阿特斯", "HJT组件技术白皮书2025", "https://static.csisolar.com/wp-content/uploads/sites/9/2025/09/24143409/阿特斯HJT-组件技术白皮书.20250915.pdf"],
    ["晶澳", "产品碳足迹报告", "https://www.jasolar.com/uploadfile/2024/0705/17201441627d66d3.pdf"],
    ["国家能源局", "绿证百问百答2025", "https://www.nea.gov.cn/20250318/78dbc76b24434bd9ae9db87c3e1b18eb/"],
]
write_sheet(wb1, "10_数据源清单", "数据源清单", ["机构", "文献/产品", "URL"], rows)

wb1.properties.creator = "Z.ai"
f1 = os.path.join(OUT_DIR, "光伏发电碳排放核算基础数据库_数据集.xlsx")
wb1.save(f1)
print("saved:", f1)

# =====================================================================
# 工作簿 2：光伏发电反射量化基础数据库
# =====================================================================
wb2 = Workbook()

ws = wb2.active
ws.title = "00_说明"
ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 3
ws['B2'] = "光伏发电反射量化基础数据库 · 数据集"
ws['B2'].font = font_title()
info = [
    "用途：支撑《光伏发电反射量化基础数据库及配套软件》建设，数据可直接导入 MySQL（表结构见 db_docs/反射量化库_数据清单与表设计.md）。",
    "调研时间：2026-12；来源含 PVsyst/IEA PVPS/NASA 教科书级反照率表（Oke《Boundary Layer Climates》）、中文实测文献（青海共和/腾格里/乌鲁木齐电站）、GCM 模拟研究（Science/Nat. Clim. Change/GRL）、遥感数据产品（MODIS/GLASS/CERES）。",
    "高反射光伏三档（传统 0.16 / HR-PV 0.60 / 镜面 0.95）为项目标定值，公开文献无对应数值，已标注。",
    "sheet 索引：01 下垫面反照率｜02 组件与系统反照率｜03 电站实测研究｜04 热岛效应定量｜05 全球尺度模拟｜06 辐射与换算参数｜07 中国太阳能资源分区｜08 高反射与涂层｜09 双面与GCR｜10 遥感数据集｜11 数据源清单",
]
for i, t in enumerate(info):
    c = ws.cell(row=4 + i * 2, column=2, value=t)
    c.font = font_body()
    c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells(start_row=4 + i * 2, start_column=2, end_row=5 + i * 2, end_column=8)
    ws.row_dimensions[4 + i * 2].height = 30

# -- 01 下垫面反照率 --
rows = [
    ["新雪", 0.80, 0.95, 0.87, "MOSAiC/UC Boulder;PVsyst工程表取0.82", "MOSAiC/PVsyst"],
    ["融化/旧雪", 0.40, 0.70, 0.55, "—", "MOSAiC/UCL教科书(0.75-0.90为新雪)"],
    ["海冰", 0.30, 0.60, None, "—", "UCL陆面教科书Table 1.3"],
    ["沙漠沙地(干)", 0.21, 0.60, 0.40, "典型~0.40", "MOSAiC/IEA PVPS"],
    ["戈壁/荒漠(半干旱)", 0.20, 0.25, 0.25, "美国西南荒漠参考面实测", "Broadbent 2019 AMS JAMC"],
    ["裸土", 0.05, 0.17, 0.17, "黑土0.08-0.13;湿土0.05-0.15", "MOSAiC/IEA PVPS"],
    ["盐碱地/盐沼", 0.40, 0.50, None, "综合值", "PSU EARTH103等综合"],
    ["耕地/农田", 0.18, 0.25, None, "—", "MyNASAData"],
    ["草地(短草)", 0.15, 0.26, 0.20, "PVsyst鲜草0.26;Oke短草0.16-0.26", "MyNASAData/PVsyst/Oke 1987"],
    ["湿地", 0.10, 0.18, None, "综合值", "综合"],
    ["稀树草原", 0.15, 0.20, None, "综合值", "IPCC SRCCL Ch.2等"],
    ["灌木", 0.15, 0.25, None, "综合值", "综合"],
    ["落叶林", 0.15, 0.20, None, "—", "MyNASAData"],
    ["针叶林", 0.08, 0.15, None, "—", "MOSAiC"],
    ["苔原", 0.15, 0.80, None, "雪覆时高值", "IOP 2025"],
    ["冰盖(格陵兰/南极干雪)", 0.60, 0.90, None, "—", "PSU/极地研究"],
    ["水面(开阔海洋)", 0.05, 0.15, 0.06, "典型~0.06", "MyNASAData/UCL"],
    ["混凝土/浅色砾石", 0.25, 0.40, None, "城市整体0.10-0.22", "IEA PVPS/PVsyst/Oke(0.10-0.35)"],
    ["沥青", 0.04, 0.20, 0.12, "Oke:0.05-0.20;Wikipedia:0.04-0.12", "Oke 1987/Wikipedia"],
    ["波纹铁皮", 0.10, 0.16, None, "城市屋面材料", "Oke 1987 p.281"],
    ["深色屋顶", 0.10, 0.12, None, "—", "Wikipedia Albedo"],
    ["地球行星平均", 0.30, None, 0.30, "—", "MyNASAData"],
]
write_sheet(wb2, "01_下垫面反照率", "下垫面反照率典型值",
            ["下垫面", "下限", "上限", "典型值", "备注", "来源"],
            rows, num_cols=(2, 3, 4))

# -- 02 组件与系统反照率 --
rows = [
    ["常规晶硅组件(正面)", 0.05, 0.10, None, "文献常用值", "工程经验值"],
    ["传统组件(项目标定)", None, None, 0.16, "含玻璃/电池片加权", "项目标定值(huaneng2)"],
    ["HR-PV高反射组件(项目标定)", None, None, 0.60, "公开文献无对应数值", "项目标定值(huaneng2)"],
    ["镜面组件(项目标定)", None, None, 0.95, "参照CSP银镜0.92-0.945标定", "项目标定值(huaneng2)"],
    ["双面双玻(正面)", None, None, None, "与单玻相近;背面由地面反照率驱动", "IEA PVPS/PVsyst"],
    ["双面-透明背板 双面率", 70, 70, None, "%", "JinkoSolar白皮书"],
    ["双面-双玻 双面率", 75, 80, None, "%", "JinkoSolar白皮书"],
    ["双面-透明背板 背面透光率", 90, 90, None, "%", "JinkoSolar白皮书"],
    ["双面-双玻 背面透光率", 91, 92, None, "%", "JinkoSolar白皮书"],
    ["CSP银镀膜玻璃镜", 0.92, 0.945, 0.92, "太阳加权半球反射率;0.92为保守设计值;污染损失0.2-1%/天", "Jamali 2019综述/Migo Glass/Rioglass"],
    ["PERC/薄膜组件单独反照率", None, None, None, "公开文献未查到(标注缺口)", "—"],
    ["倾角影响", None, None, None, "大入射角(早晚)反照率更高;草地长波反射更强", "NREL/TP-76135 Marion"],
]
write_sheet(wb2, "02_组件与系统反照率", "光伏组件/系统反照率",
            ["类型", "下限", "上限", "典型值", "备注", "来源/依据"],
            rows, num_cols=(2, 3, 4))

# -- 03 电站实测研究 --
rows = [
    ["Li et al. 2022", "中国", 0.14, 0.23, 39.1, "净辐射升高", "站点观测", "Renewable Energy(S0960148121015123)"],
    ["沙漠电站研究 2017", "沙漠(国外)", 0.19, 0.26, 26.9, "日均反照率对比", "站内外对比", "ResearchGate 312660952"],
    ["Broadbent et al. 2019", "美国亚利桑那", None, None, None, "反照率下降;白天近地表热岛;夜间略降温", "涡度相关", "AMS JAMC jamc-d-18-0271.1"],
    ["Xu et al. 2024", "全球", None, None, None, "反照率↓、植被↓、LST时空异质", "MODIS遥感", "Solar Energy(S0038092X23008320)"],
    ["Wei et al. 2024", "全球", None, None, None, "全球平均反照率降幅-0.0128", "遥感评估", "Nat. Comm. Earth Env.(s43247-024-01619-w)"],
    ["尚小伟等 2025", "中国荒漠", None, None, None, "暖季向上短波辐射与反照率降低,年均净辐射增加", "观测", "水土保持学报(10.16843/j.sswc.2024074)"],
    ["高寒荒漠对比 2026", "青海共和盆地(3200m)", None, None, None, "光伏微气象对比(旭明电站)", "观测", " Advances in Earth Science(10.11867/j.issn.1001-8166.2026.009)"],
    ["刘雅婧等 2025综述", "中国", None, None, None, "反照率降低;局地降雨增加约50%;土壤含水量增加", "综述", "水土保持通报(html.rhhz.net/sswcc/2025/2/9)"],
    ["王怡雯等 2024", "沙漠光伏产业园", None, None, None, "空气湿度、土壤含水量增加,太阳辐射降低", "气象站实测", "干旱区研究(10.13866/j.azr.2024.08.16)"],
    ["腾格里沙漠定量预测", "宁夏中卫", None, None, None, "MODIS+Landsat量化无雪地表反照率(SSA)与LST变化", "遥感", "自然资源遥感(10.6046/zrzyyg.2024404)"],
    ["乌鲁木齐电站", "新疆乌鲁木齐", None, None, 11.6, "建站后核心区反照率下降约11.6%,形成低albedo带", "Sentinel-2", "干旱区地理(10.12118/j.issn.1000-6060.2025.634)"],
    ["综述量级", "荒漠→光伏", 0.10, 0.25, None, "荒漠~0.25→光伏0.10-0.15(综述量级,非单篇实测)", "综述", "多文献综合"],
]
write_sheet(wb2, "03_电站实测研究", "电站等效反照率与局地效应实测研究",
            ["研究", "地点", "场内反照率", "参考反照率", "降幅(%)", "主要结论", "方法", "出处"],
            rows, num_cols=(3, 4, 5))

# -- 04 热岛效应 --
rows = [
    ["Barron-Gafford et al. 2016", "美国亚利桑那", 3, 4, "℃(夜间)", "比荒漠背景暖3-4℃;年均午夜+3.5℃;春夏+4.1℃", "Sci. Rep. 6:35070"],
    ["Broadbent et al. 2019", "美国亚利桑那", 1.3, None, "℃(白天,1.5m最高气温)", "夜间最低温无显著差异(纯白天效应)", "AMS JAMC"],
    ["Duan (JGR-Atmos)全球遥感", "全球", 0.03, 0.10, "℃(白天LST)", "夜间-0.09~-0.13℃;效应可忽略量级", "AGU"],
    ["Khan 2024", "全球城市", 0.2, 0.3, "℃(城市热岛降幅)", "屋顶光伏使城市热岛昼降0.2℃/夜降0.3℃", "Nat. Energy"],
    ["影响距离", "—", None, None, "—", "未查到定量表(待补)", "—"],
]
write_sheet(wb2, "04_热岛效应定量", "光伏热岛效应(PVHI)定量研究",
            ["研究", "地点", "数值(低)", "数值(高)", "单位", "结论", "出处"],
            rows, num_cols=(3, 4))

# -- 05 全球模拟 --
rows = [
    ["Li et al. 2018", "Science 361:1019", "撒哈拉风光大基地", "风场局地+2K;Sahel降水风场+0.24/光伏+0.21 mm/d;植被-降水正反馈;可满足全球能源需求3-4倍"],
    ["Lu et al. 2021", "GRL 10.1029/2020GL090789", "撒哈拉覆盖20%(S50为50%)", "全球平均地表增温+0.16℃(S20)/+0.39℃(S50);撒哈拉降水+0.1(S20)/+0.4 mm/d(S50),极端降水为主"],
    ["Hu et al. 2016", "Nat. Clim. Change 6:290-294", "CESM全球光伏", "局地降温(发电移走能量)与表面变暗增温并存;减排收益超过局地直接气候效应(具体ΔT需查全文)"],
    ["Barnes et al. 2011", "NASA ESD", "半干旱/荒漠光伏", "反照率下降、发射率上升"],
    ["Long et al. 2024", "Commun. Earth Environ.", "地球系统模式", "云-降水-发电量反馈(数值待复核)"],
    ["Power et al. 2023", "ERL", "EC-Earth碳循环耦合", "光伏部署的碳循环耦合效应"],
    ["Crook et al. 2011", "ERL", "方向区分", "注意:该文是气候变化对光伏出力的影响,非光伏影响气候,入库须区分"],
]
write_sheet(wb2, "05_全球尺度模拟", "全球尺度 GCM 模拟研究",
            ["研究", "出处", "场景", "主要结论"], rows)

# -- 06 辐射与换算参数 --
rows = [
    ["太阳常数 TSI", 1361, "W/m²", "SORCE/TIM实测(旧标准1365-1367)", "NASA/LASP"],
    ["大气顶全球平均辐照", 340, "W/m²", "=S₀/4", "计算值"],
    ["地表全球平均辐照", 170, "W/m²", "±14.5", "通行值"],
    ["反照率→辐射强迫", 1.27, "W/m²(每Δα=+0.01,全球平均,取负)", "全球平均口径", "Menon et al. 2010(OSTI 983488)"],
    ["局地辐射强迫", 20, "W/m²(区域Δα=0.09,取负)", "区域局地可达", "IPCC AR5 Ch.8"],
    ["气候反馈因子λ(纯Planck)", 0.3, "K/(W/m²)", "无反馈", "IPCC"],
    ["气候反馈因子λ(含反馈)", 0.8, "K/(W/m²)", "区间0.7-1.1;ECS≈3K÷RF(2×CO₂)≈3.7W/m²;本系统取0.81", "IPCC AR6 Ch.7"],
    ["框架文献", None, "—", "Bright et al. 2021(反照率CO₂当量);Zhu et al. 2024(Albedo-Induced GWP)", "ACP 21/9887;AGU 2023JG007848"],
]
write_sheet(wb2, "06_辐射与换算参数", "太阳辐射与反照率→辐射强迫换算参数",
            ["参数", "数值", "单位", "备注", "来源"],
            rows, num_cols=(2,))

# -- 07 中国太阳能资源分区 --
rows = [
    ["一类(最丰富)", 6680, 8400, 1850, 2333, 3200, 3300, "宁北、甘北、新疆东南、青西、藏西", "国家能源局2014/传统五类区划"],
    ["二类(很丰富)", 5852, 6680, 1626, 1850, 3000, 3200, "冀西北、晋北、内蒙古南、宁夏南、甘肃中、青东、藏东南、新疆南", "同上"],
    ["三类(丰富)", 5016, 5852, 1393, 1626, 2200, 3000, "山东、河南、冀东南、晋南、新疆北、吉辽、云南、陕北", "同上"],
    ["四类(一般)", 4190, 5016, 1164, 1393, 1400, 2200, "—", "EnergyTrend/CSPPLaza(转载)"],
    ["五类(最少)", 3344, 4190, 929, 1164, 1000, 1400, "—", "同上"],
    ["GB/T 31155-2014 A级", 6300, None, 1750, None, None, None, "≥6300 MJ/m²(最丰富)", "国标全文公开系统"],
    ["GB/T 31155-2014 B级", 5040, 6300, 1400, 1750, None, None, "很丰富", "同上"],
    ["GB/T 31155-2014 C级", 3780, 5040, 1050, 1400, None, None, "丰富", "同上"],
    ["GB/T 31155-2014 D级", None, 3780, None, 1050, None, None, "一般(≤3780 MJ/m²)", "同上"],
]
write_sheet(wb2, "07_中国太阳能资源分区", "中国太阳能资源分区（注意新旧两套体系勿混用）",
            ["分区/等级", "年辐射下限(MJ/m²)", "年辐射上限(MJ/m²)", "年辐射下限(kWh/m²)", "年辐射上限(kWh/m²)", "日照下限(h)", "日照上限(h)", "代表区域", "来源"],
            rows, num_cols=(2, 3, 4, 5, 6, 7))

# -- 08 高反射与涂层 --
rows = [
    ["白色PVC/TPO卷材 SR(初始)", 0.80, 0.87, "太阳反射率", "CRRC屋面产品目录"],
    ["白色PVC/TPO卷材 SR(3年老化)", 0.60, 0.75, "太阳反射率", "CRRC"],
    ["PVDF/Kynar涂层 ε", 0.85, 0.90, "热发射率", "CRRC"],
    ["SRI参考", None, None, "SR0.85+ε0.85对应SRI≈100+", "CRRC SRI文件"],
    ["Purdue多孔聚合物漆", 0.96, 0.99, "太阳反射率", "辐射制冷涂层(ε0.97)"],
    ["Science 2023辐冷玻璃涂层", 0.96, None, "太阳反射率", "ε≈0.95"],
    ["IEEE 2025介电复合涂层", 0.94, 0.96, "SR(低)~ε(高)", "ε0.96"],
    ["彩色TiO₂涂层", 0.96, None, "太阳反射率", "—"],
    ["辐射制冷应用于光伏", None, None, "涂层可使组件表面温度低于环境气温", "通威技术博客"],
    ["高反地面反射体", 4.5, None, "%(发电增益,上限)", "主要利双面"],
    ["0.2→0.96屋顶反射率情景", None, None, "屋顶改造气候效益评估", "Anand et al. 2021"],
    ["立邦/PPG单品数据", None, None, "待补:需厂商TDS或CRRC目录逐品录入", "缺口"],
]
write_sheet(wb2, "08_高反射与涂层", "高反射与辐射制冷涂层特性",
            ["对象", "数值(低)", "数值(高)", "指标", "来源"],
            rows, num_cols=(2, 3))

# -- 09 双面与 GCR --
rows = [
    ["双面增益(地面反照率0.2-0.3,单轴跟踪)", 0, 10, "%", "IEA PVPS Task 13 (2021)"],
    ["双面增益(跟踪+高反照率地面,上限)", None, 28, "%", "IEA PVPS/Burns McDonald"],
    ["混凝土/白砾石地面反照率", 0.25, 0.40, "—", "Heaven Green Energy"],
    ["沙地反照率(双面口径)", 0.30, 0.35, "—", "同上"],
    ["GCR典型值", 0.35, 0.45, "=组件宽度/桩距(=PV面积/占地面积)", "PVsyst/Detra Solar"],
    ["有效反照率(考虑行间自遮蔽)", 0.17, 0.26, "实测", "McIntosh et al. 2020 (OSTI 1644095)"],
    ["视角因子模型", None, None, "背面辐照=地面反照率×地面-组件视角因子;GCR越大有效反照率贡献越小", "pvlib/PVsyst/ASME"],
    ["NREL Marion系列", None, None, "实测+卫星反照率用于双面评估", "OSTI 1763970;NREL/TP-76135"],
]
write_sheet(wb2, "09_双面与GCR", "双面增益、地面反照率与GCR",
            ["对象", "数值(低)", "数值(高)", "单位/说明", "来源"],
            rows, num_cols=(2, 3))

# -- 10 遥感数据集 --
rows = [
    ["MODIS MCD43A3 v6.1", "NASA", "500 m", "16天合成(日尺度)", "黑空/白空反照率,Terra+Aqua", "earthdata.nasa.gov / GEE / AWS opendata"],
    ["MCD43A3N RT", "NASA", "500 m", "近实时", "近实时版", "Earthdata"],
    ["GLASS反照率产品", "北京师范大学(国产)", "250m/500m/0.05°", "1981-至今", "全球无缝反照率,AVHRR+MODIS+VIIRS", "glass-product.bnu.edu.cn"],
    ["VIIRS VNP43", "NOAA", "—", "—", "VIIRS反照率产品", "NOAA JPSS ATBD"],
    ["Sentinel-2/Landsat宽波段反照率", "ESA/USGS", "10-30 m", "—", "HLS BRDF归一化/Hi-Phen高分辨率产品", "Frontiers/Hi-Phen"],
    ["CERES", "NASA LaRC", "—", "—", "TOA/地表长短波辐射通量(netCDF)", "ceres.larc.nasa.gov/data"],
    ["Global Solar Power Tracker", "GEM", "电站级", "持续更新", "全球PV/CSP电站分布与状态,可下载", "globalenergymonitor.org"],
    ["Global Dataset of Solar Power Plants", "arXiv", "电站足迹", "—", "基于GEM的电站足迹数据集", "arXiv 2603.20601"],
]
write_sheet(wb2, "10_遥感数据集", "可挂接的遥感/分布数据集",
            ["数据集", "提供方", "分辨率", "时间范围", "说明", "获取入口"], rows)

# -- 11 数据源 --
rows = [
    ["AMS", "Broadbent 2019 亚利桑那电站观测", "https://journals.ametsoc.org/view/journals/apme/58/5/jamc-d-18-0271.1.xml"],
    ["Nature", "Barron-Gafford 2016 PV热岛", "https://www.nature.com/articles/srep35070"],
    ["Nature", "Wei et al. 2024 全球反照率降幅", "https://www.nature.com/articles/s43247-024-01619-w"],
    ["Science", "Li et al. 2018 撒哈拉风光基地", "https://www.science.org/doi/10.1126/science.aar5629"],
    ["AGU", "Lu et al. 2021 GRL 撒哈拉光伏模拟", "https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2020GL090789"],
    ["AGU", "Hu et al. 2016 Nat. Clim. Change", "https://www.osti.gov/biblio/1565456"],
    ["OSTI", "Menon et al. 反照率辐射强迫", "https://www.osti.gov/servlets/purl/983488"],
    ["NREL", "Albedo Data for Bifacial PV", "https://www.nrel.gov/docs/fy20osti/76135.pdf"],
    ["OSTI", "McIntosh 2020 有效反照率实测", "https://www.osti.gov/servlets/purl/1644095"],
    ["IEA PVPS", "Task 13 双面组件与系统 2021", "https://iea-pvps.org/wp-content/uploads/2021/04/IEA-PVPS-T13-14_2021-Bifacial-Photovoltaic-Modules-and-Systems-report.pdf"],
    ["Oke", "Boundary Layer Climates 2nd ed. 1987", "https://www.chonlatit.com/data/air/BoundaryLayerClimate.pdf"],
    ["Noah-MP", "陆面模式参数表 MPTABLE.TBL", "https://github.com/NOAA-OWP/noah-owp-modular/blob/main/parameters/MPTABLE.TBL"],
    ["CRRC", "冷屋顶产品目录与SRI", "https://coolroofs.org/directory/roof"],
    ["JinkoSolar", "透明背板vs双玻白皮书", "https://jinkosolar.us/wp-content/uploads/2020/12/Transparent-Backsheet-VS-Dual-Glass.pdf"],
    ["国家能源局", "太阳能资源区划2014", "https://www.nea.gov.cn/2014-08/03/c_133617073.htm"],
    ["国标", "GB/T 31155-2014", "https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=8327621DA9761762427A760CC5F3FE73"],
    ["中文文献", "尚小伟等2025 荒漠光伏气候生态", "https://zgstbck.xml-journal.net/cn/article/pdf/preview/10.16843/j.sswc.2024074.pdf"],
    ["中文文献", "刘雅婧等2025 综述", "https://html.rhhz.net/sswcc/html/2025/2/2025-2-9.htm"],
    ["中文文献", "乌鲁木齐电站Sentinel-2", "http://alg.xjegi.com/CN/10.12118/j.issn.1000-6060.2025.634"],
    ["GLASS", "全球陆表反照率产品", "http://glass-product.bnu.edu.cn"],
    ["pvlib", "双面建模视角因子", "https://pvlib-python.readthedocs.io/en/stable/user_guide/modeling_topics/bifacial.html"],
]
write_sheet(wb2, "11_数据源清单", "数据源清单", ["机构", "文献/产品", "URL"], rows)

wb2.properties.creator = "Z.ai"
f2 = os.path.join(OUT_DIR, "光伏发电反射量化基础数据库_数据集.xlsx")
wb2.save(f2)
print("saved:", f2)
