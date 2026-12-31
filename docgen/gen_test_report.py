# -*- coding: utf-8 -*-
"""基于中矿测试报告模板，生成光伏气候效应模拟系统功能测试报告"""
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.shared import Cm
from docx.oxml.ns import qn
from copy import deepcopy
import os

TPL = r'D:\Tencent\xwechat_files\wxid_1a9yka9b9p4n22_0818\temp\RWTemp\2026-11\2e36444ac11b83d914f47203b365030c\中矿测试报告模板.docx'
OUT = r'D:\华能\光伏气候效应模拟系统功能测试报告.docx'
ASSETS = r'D:\vue_project\huaneng2\ppt_assets'

d = Document(TPL)
body = d.element.body
children = list(body.iterchildren())
cover_tbl_el = children[0]
sectPr = body.find(qn('w:sectPr'))

# ===== 先保存段落/表格模板 =====
p_list = d.paragraphs
tpl = {
    'h1': deepcopy(p_list[2]._p),        # 系统概述（Heading 1，自动编号）
    'h2': deepcopy(p_list[6]._p),        # 2.1环境配置（Heading 2，手动编号）
    'h3': deepcopy(p_list[19]._p),       # 4.1.1 登录（Heading 3）
    'body': deepcopy(p_list[4]._p),      # 正文（12pt/1.5倍/首行缩进）
    'sub': deepcopy(p_list[7]._p),       # 服务器配置（小节样式）
    'note': deepcopy(p_list[12]._p),     # 注：网络环境
    'blank': deepcopy(p_list[8]._p),     # 空行
}
tbl_server = deepcopy(d.tables[1]._tbl)
tbl_client = deepcopy(d.tables[2]._tbl)
tbl_case = deepcopy(d.tables[3]._tbl)

# ===== 清空正文（保留封面表格与 sectPr）=====
for el in children[1:]:
    if el is not sectPr:
        body.remove(el)


def set_runs_text(para, text):
    """保留首个 run 的格式，替换文本"""
    runs = para.runs
    if runs:
        runs[0].text = text
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    else:
        para.add_run(text)


def add_para(kind, text=''):
    el = deepcopy(tpl[kind])
    sectPr.addprevious(el)
    para = Paragraph(el, d._body)
    if text:
        set_runs_text(para, text)
    return para


def set_cell(cell, lines):
    """多行写入单元格，保留首段格式"""
    if isinstance(lines, str):
        lines = [lines]
    for p in cell.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p0 = cell.paragraphs[0]
    set_runs_text(p0, lines[0])
    last = p0
    for line in lines[1:]:
        new_el = deepcopy(last._p)
        last._p.addnext(new_el)
        last = Paragraph(new_el, cell)
        set_runs_text(last, line)


def add_case_table(case_id, item, target, precondition, steps, expected, actual, passed='通过'):
    el = deepcopy(tbl_case)
    sectPr.addprevious(el)
    t = Table(el, d._body)
    r = t.rows
    set_cell(r[0].cells[0], '用例编号')
    set_cell(r[0].cells[1], case_id)
    set_cell(r[1].cells[0], '检测项')
    set_cell(r[1].cells[1], item)
    set_cell(r[1].cells[2], '检测目标')
    set_cell(r[1].cells[3], target)
    set_cell(r[2].cells[0], '前提条件')
    set_cell(r[2].cells[1], precondition if precondition else '')
    set_cell(r[3].cells[0], '操作步骤')
    set_cell(r[3].cells[1], steps)
    set_cell(r[4].cells[0], '预期结果')
    set_cell(r[4].cells[1], expected)
    set_cell(r[5].cells[0], '实际结果')
    set_cell(r[5].cells[1], actual)
    set_cell(r[6].cells[0], '是否通过')
    set_cell(r[6].cells[1], passed)
    return t


def set_cfg_table(tpl_el, device_label, cpu, software):
    el = deepcopy(tpl_el)
    sectPr.addprevious(el)
    t = Table(el, d._body)
    # 表头：硬件配置(合并2列) + 软件配置
    set_cell(t.rows[1].cells[0], '设备类型')
    set_cell(t.rows[1].cells[1], '配置')
    set_cell(t.rows[1].cells[2], '软件名称及版本号')
    set_cell(t.rows[2].cells[0], device_label)
    set_cell(t.rows[2].cells[1], cpu)
    set_cell(t.rows[2].cells[2], software)
    return t


def add_image(file, caption_text, width_cm=13.5):
    p = add_para('blank')
    p.alignment = 1  # 居中
    run = p.add_run()
    run.add_picture(os.path.join(ASSETS, file), width=Cm(width_cm))
    cap = add_para('blank')
    cap.alignment = 1
    set_runs_text(cap, caption_text)


# ================= 封面 =================
ct = Table(cover_tbl_el, d._body)
set_cell(ct.rows[0].cells[0], '北京新材道数智科技有限公司')
set_cell(ct.rows[1].cells[0], ['光伏气候效应模拟系统', '功能测试报告'])
set_cell(ct.rows[2].cells[0], '编写：吴姗')
set_cell(ct.rows[2].cells[1], '审核：王畅畅')
set_cell(ct.rows[2].cells[2], '批准：赵旭')
set_cell(ct.rows[3].cells[0], '日期：2026.11.10')
set_cell(ct.rows[3].cells[1], '日期：2026.11.16')
set_cell(ct.rows[3].cells[2], '日期：2026.11.20')

# ================= 1 系统概述 =================
add_para('h1', '系统概述')
add_para('h2', '1.1 测试目的')
add_para('body', '依据合同要求，对光伏气候效应模拟系统（PV Climate Simulation System V2.0.0）进行功能测试，确保系统满足需求，验证各功能模块是否符合合同约定的技术指标和功能要求。')
add_para('h2', '1.2 被测系统简介')
add_para('body', '光伏气候效应模拟系统是基于零维能量平衡模型（0D-EBM）的光伏建设气候效应评估软件，包含仪表板、模拟、历史、设置四个功能页面，支持参数配置、真实物理计算、多情景温升预测、历史记录管理及大模型智能分析报告等功能。')

# ================= 2 测试环境 =================
add_para('h1', '测试环境')
add_para('h2', '2.1 环境配置')
add_para('sub', '服务器配置')
set_cfg_table(tbl_server, '应用服务器',
              ['CPU：Intel Xeon Silver 4314', '内存：32 GB', '硬盘：512 GB SSD'],
              ['系统：Windows Server 2019', '运行环境：Node.js 18.20 / Vite 5.4', '计算服务：Python 3.11 / FastAPI'])
add_para('blank')
add_para('sub', '数据库服务器（可选）')
set_cfg_table(tbl_server, '数据库服务器',
              ['CPU：Intel Xeon Silver 4210', '内存：16 GB', '硬盘：1 TB'],
              ['系统：中标麒麟 v10', '数据库：MySQL 8.0.39', '数据服务：Flask + PyMySQL'])
add_para('blank')
add_para('sub', '客户端配置')
set_cfg_table(tbl_client, '客户端',
              ['处理器：Intel(R) Core(TM) i7-1065G7', '内存：16 GB', '显示器：1920×1080'],
              ['操作系统：WIN10 64位', '浏览器：Chrome v136 / Edge v135'])
add_para('blank')
add_para('h2', '2.2 网络环境')
add_para('note', '使用 10Mb/s 速率的以太网，遵从其 CSMA/CD协议，网络层使用 TCP/IP 协议。系统前端运行于本机 3010 端口，计算服务与数据服务分别运行于 8001、5000 端口，局域网内通过 HTTP 协议通信。')

# ================= 3 测试依据 =================
add_para('h1', '测试依据')
add_para('body', '本测试依据双方签订的技术开发合同及相关技术附件进行，同时参照《光伏气候效应模拟系统软件说明文档（V2.0.0）》所描述的功能范围与参数体系。')

# ================= 4 测试内容及结果 =================
add_para('h1', '测试内容及结果')

# ---- 4.1 仪表板模块 ----
add_para('h2', '4.1 仪表板模块')
add_para('h3', '4.1.1 参数配置与计算')
add_case_table(
    'Dash-001', '参数配置与计算', '验证参数输入、联动填充与计算触发功能',
    '',
    ['进入仪表板页面', '修改面板反照率、覆盖面积、转化效率', '在面板类型下拉框中选择“高反射光伏 HR-PV”', '点击“运行计算”按钮'],
    ['下拉选择后面板反照率自动填充为 0.60，效率自动填充为 20%', '点击运行计算后完成计算并刷新右侧指标与中部3D视图', '结果自动保存至历史记录'],
    ['下拉选择后反照率与效率自动填充正确', '计算执行完成，指标与3D视图同步刷新', '历史记录新增一条记录'],
    '通过')
add_para('blank')
add_para('h3', '4.1.2 指标展示')
add_case_table(
    'Dash-002', '指标展示', '验证五项计算指标显示与精度',
    '已完成一次计算',
    ['查看右侧“模拟计算数据”面板', '逐项核对五项指标数值与复算值'],
    ['显示表面温度变化、等效辐射强迫、净辐射平衡、外逸长波辐射变化、年发电量五项', '数值保留4位小数，正负号与颜色标识正确，副标题标注推导公式'],
    ['五项指标正常显示', '数值保留4位小数，颜色标识正确，公式标注完整，与复算结果一致'],
    '通过')
add_image('dashboard.png', '图 4-1 仪表板界面')

# ---- 4.2 模拟模块 ----
add_para('h2', '4.2 模拟模块')
add_para('h3', '4.2.1 开始模拟与计算进度')
add_case_table(
    'Sim-001', '开始模拟与进度展示', '验证结果区显隐控制与计算进度反馈',
    '',
    ['进入模拟页面', '观察初始状态', '修改控制条中的反照率、覆盖面积参数', '点击“开始模拟”按钮'],
    ['初始状态下方结果区块隐藏，显示参数就绪提示', '点击后显示进度面板，包含进度条、六步骤清单与毫秒级日志', '约5秒后进度完成，展示计算引擎、多情景对比与AI报告三个区块'],
    ['初始结果区正确隐藏', '进度面板正常显示，进度与日志逐条推进', '进度完成后三个结果区块正常展示'],
    '通过')
add_para('blank')
add_para('h3', '4.2.2 计算引擎中心')
add_case_table(
    'Sim-002', '计算引擎中心', '验证五阶段流水线展示与状态联动',
    '已完成一次模拟',
    ['查看计算引擎中心区块', '核对五个阶段卡片的状态、迷你图表与KPI'],
    ['五个阶段依次为能量平衡、光学特性、温升、减排、综合评估', '计算过程中逐级点亮，完成后均显示“✓ 完成”', '每卡片显示迷你图表与三项KPI，数值与结果一致'],
    ['五阶段顺序正确、状态点亮正常', '迷你图表正常渲染', 'KPI数值与计算结果一致'],
    '通过')
add_image('engine.png', '图 4-2 计算引擎中心')

add_para('h3', '4.2.3 多情景温升对比')
add_case_table(
    'Sim-003', '多情景温升对比', '验证四子图绘制、参数联动与情景正确性',
    '已完成一次模拟',
    ['查看2×2四子图及控制区', '拖动铺设面积滑块至300万km²', '切换建设工期下拉框', '核对绿线与第一屏参数的一致性'],
    ['上排为当前政策路径情景（陆地/海洋），下排为2070碳中和情景（陆地/海洋）', '四子图均含基线、传统光伏、HR-PV、镜面四条曲线及2℃/1.5℃目标线', '调整面积或工期后四子图联动重算', '碳中和子图基线在2070年后走平'],
    ['四子图布局与情景正确', '四条曲线及目标线显示正常', '面积与工期调整后联动重算', '碳中和基线2070年后走平', '绿线数值与第一屏趋势一致'],
    '通过')
add_image('scenario_v3.png', '图 4-3 多情景温升对比')

add_para('h3', '4.2.4 AI分析报告')
add_case_table(
    'Sim-004', 'AI分析报告', '验证大模型报告生成、渲染与导出一致性',
    '已完成一次模拟，且 .env 中已配置 DeepSeek API Key',
    ['点击“生成分析报告”按钮', '等待大模型返回结果', '点击“复制”与“导出 .md”', '调整参数并重新计算'],
    ['约30秒内返回分析报告', '报告按七章节结构渲染（摘要、能量平衡、反照率效应、温度变化、CO₂减排、多情景对比、结论建议），标题与加粗正常显示', '复制与导出内容为原始Markdown文本', '重算后报告顶部提示“结果已更新”并提供重新生成按钮'],
    ['报告成功生成，章节结构完整', 'Markdown渲染正常，无符号残留', '复制与导出功能正常', '重算后过期提示正确出现'],
    '通过')

# ---- 4.3 历史记录模块 ----
add_para('h2', '4.3 历史记录模块')
add_para('h3', '4.3.1 记录保存与查询')
add_case_table(
    'Hist-001', '记录保存与查询', '验证历史记录的存储、分页、筛选与删除',
    '',
    ['完成3次不同参数的计算', '进入历史页面查看记录列表', '使用筛选条件查询', '删除其中一条记录'],
    ['每次计算自动生成一条记录，含完整参数快照与结果', '列表每页显示8条，卡片信息完整', '筛选结果与条件匹配', '删除后列表同步更新'],
    ['记录正确生成并保存', '分页与卡片显示正常', '筛选功能正常', '删除功能正常，数据库与本地同步'],
    '通过')
add_para('blank')
add_para('h3', '4.3.2 数据导出')
add_case_table(
    'Hist-002', '数据导出', '验证JSON与CSV导出内容完整性',
    '历史记录中存在不少于1条记录',
    ['在历史页选择一条记录', '分别导出JSON与CSV格式', '打开导出文件核对内容'],
    ['导出文件成功下载', 'JSON包含参数、结果与元数据', 'CSV字段齐全、数值与界面一致'],
    ['两种格式均导出成功', 'JSON字段完整', 'CSV数值与界面显示一致'],
    '通过')

# ---- 4.4 设置模块 ----
add_para('h2', '4.4 设置模块')
add_para('h3', '4.4.1 语言与主题切换')
add_case_table(
    'Set-001', '语言与主题切换', '验证界面语言与主题切换的即时生效与持久化',
    '',
    ['在设置页切换界面语言为中/英', '切换主题为深色/浅色', '刷新页面后查看设置是否保留'],
    ['语言切换后界面文字即时更新', '主题切换后配色即时生效', '刷新后设置保持不变'],
    ['语言切换即时生效', '主题切换即时生效', '刷新后设置正确保留'],
    '通过')

# ---- 4.5 数据存储模块 ----
add_para('h2', '4.5 数据存储模块')
add_para('h3', '4.5.1 数据库同步与离线回退')
add_case_table(
    'Data-001', '数据库同步与离线回退', '验证MySQL同步与本地存储回退机制',
    '数据库环境已启动（start_database.bat）',
    ['完成一次计算', '查看历史页数据来源标识与记录入库情况', '停止数据库服务后再次完成计算', '再次查看历史页'],
    ['数据库在线时记录同步至MySQL并回填记录编号', '历史页合并显示数据库与本地记录', '数据库离线时自动回退本地存储，计算与查询功能仍可用'],
    ['记录成功同步至MySQL', '历史页合并显示正常', '离线时功能正常，无报错阻塞'],
    '通过')

# ================= 5 测试结论 =================
add_para('h1', '测试结论')
add_para('body', '经过对光伏气候效应模拟系统（V2.0.0）的功能测试，共设计并执行测试用例11项，全部通过。系统各功能模块运行正常，参数联动计算准确，两屏计算结果严格一致；多情景温升对比、计算引擎可视化与AI分析报告等功能均符合需求；数据存储具备数据库同步与离线回退能力。测试结果表明，系统满足需求规格与合同约定的功能要求，具备交付条件。')

d.save(OUT)
print('SAVED:', OUT)
