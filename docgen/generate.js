const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  HeadingLevel, AlignmentType, BorderStyle, WidthType, ShadingType,
  TableLayoutType, ImageRun, PageBreak, Header, Footer, PageNumber,
  NumberFormat, TableOfContents, VerticalAlign
} = require("docx");
const { imageSize } = require("image-size");
const fs = require("fs");
const path = require("path");

const ASSETS = "D:/vue_project/huaneng2/ppt_assets";

// ============ 调色板 DM-1 深青科技 ============
const P = {
  bg: "162235", accent: "37DCF2",
  cover: { titleColor: "FFFFFF", subtitleColor: "B0B8C0", metaColor: "90989F", footerColor: "687078" },
  table: { headerBg: "1B6B7A", headerText: "FFFFFF", accentLine: "1B6B7A", innerLine: "C8DDE2", surface: "EDF3F5" },
};
const TEXT = "16233A", MUTED = "5D6C86";
const FONT_BODY = { eastAsia: "Microsoft YaHei", ascii: "Arial" };
const FONT_HEAD = { eastAsia: "SimHei", ascii: "Arial" };

const NB = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const noBorders = { top: NB, bottom: NB, left: NB, right: NB };
const allNoBorders = { top: NB, bottom: NB, left: NB, right: NB, insideHorizontal: NB, insideVertical: NB };

// ============ 封面工具（R1 配方） ============
function splitTitleLines(title, charsPerLine) {
  if (title.length <= charsPerLine) return [title];
  const lines = []; let remaining = title;
  while (remaining.length > charsPerLine) {
    lines.push(remaining.slice(0, charsPerLine));
    remaining = remaining.slice(charsPerLine);
  }
  if (remaining) lines.push(remaining);
  return lines;
}
function calcTitleLayout(title, maxWidthTwips, preferredPt = 40, minPt = 24) {
  const charsPerLine = (pt) => Math.floor(maxWidthTwips / (pt * 20));
  let titlePt = preferredPt, lines;
  while (titlePt >= minPt) {
    const cpl = charsPerLine(titlePt);
    if (cpl < 2) { titlePt -= 2; continue; }
    lines = splitTitleLines(title, cpl);
    if (lines.length <= 3) break;
    titlePt -= 2;
  }
  if (!lines || lines.length > 3) lines = splitTitleLines(title, charsPerLine(minPt));
  return { titlePt, titleLines: lines };
}
function calcCoverSpacing(p) {
  const { titleLineCount = 1, titlePt = 36, hasSubtitle = false, hasEnglishLabel = false,
    metaLineCount = 0, fixedHeight = 800, pageHeight = 16838 } = p;
  const usable = pageHeight - 1200;
  const content = titleLineCount * (titlePt * 23 + 200) + (hasSubtitle ? 12 * 23 + 600 : 0)
    + (hasEnglishLabel ? 9 * 23 + 600 : 0) + metaLineCount * (10 * 23 + 100) + fixedHeight + 900;
  const remaining = Math.max(usable - content, 400);
  const FOOTER_MIN = 800;
  const rawTop = Math.floor(remaining * 0.45), rawBottom = Math.floor(remaining * 0.45);
  const bottomSpacing = Math.max(rawBottom, FOOTER_MIN);
  const topSpacing = Math.max(rawTop - Math.max(0, FOOTER_MIN - rawBottom), 400);
  return { topSpacing, bottomSpacing };
}
function buildCoverR1(config) {
  const C = config.palette;
  const padL = 1200, padR = 800;
  const availableWidth = 11906 - padL - padR - 300;
  const { titlePt, titleLines } = calcTitleLayout(config.title, availableWidth, 40, 24);
  const spacing = calcCoverSpacing({
    titleLineCount: titleLines.length, titlePt,
    hasSubtitle: !!config.subtitle, hasEnglishLabel: !!config.englishLabel,
    metaLineCount: (config.metaLines || []).length, fixedHeight: 400,
  });
  const accentLeft = { style: BorderStyle.SINGLE, size: 8, color: C.accent, space: 12 };
  const children = [];
  children.push(new Paragraph({ spacing: { before: spacing.topSpacing } }));
  if (config.englishLabel) {
    children.push(new Paragraph({
      indent: { left: padL, right: padR }, spacing: { after: 500 },
      border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: C.accent, space: 8 } },
      children: [new TextRun({ text: config.englishLabel.split("").join("  "), size: 18, color: C.accent, font: { ascii: "Calibri", eastAsia: "SimHei" }, characterSpacing: 40 })],
    }));
  }
  for (let i = 0; i < titleLines.length; i++) {
    children.push(new Paragraph({
      indent: { left: padL },
      spacing: { after: i < titleLines.length - 1 ? 100 : 300, line: Math.ceil(titlePt * 23), lineRule: "atLeast" },
      children: [new TextRun({ text: titleLines[i], size: titlePt * 2, bold: true, color: C.cover.titleColor, font: FONT_HEAD })],
    }));
  }
  if (config.subtitle) {
    children.push(new Paragraph({
      indent: { left: padL }, spacing: { after: 800 },
      children: [new TextRun({ text: config.subtitle, size: 24, color: C.cover.subtitleColor, font: FONT_BODY })],
    }));
  }
  for (const line of (config.metaLines || [])) {
    children.push(new Paragraph({
      indent: { left: padL + 200 }, spacing: { after: 80 },
      border: { left: accentLeft },
      children: [new TextRun({ text: line, size: 24, color: C.cover.metaColor, font: FONT_BODY })],
    }));
  }
  children.push(new Paragraph({ spacing: { before: spacing.bottomSpacing } }));
  children.push(new Paragraph({
    indent: { left: padL, right: padR },
    border: { top: { style: BorderStyle.SINGLE, size: 2, color: C.accent, space: 8 } },
    spacing: { before: 200 },
    children: [
      new TextRun({ text: config.footerLeft || "", size: 16, color: C.cover.footerColor, font: { ascii: "Arial" } }),
      new TextRun({ text: "                                        " }),
      new TextRun({ text: config.footerRight || "", size: 16, color: C.cover.footerColor, font: { ascii: "Arial" } }),
    ],
  }));
  return [new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    layout: TableLayoutType.FIXED,
    borders: allNoBorders,
    rows: [new TableRow({
      height: { value: 16838, rule: "exact" },
      children: [new TableCell({
        shading: { type: ShadingType.CLEAR, fill: C.bg }, borders: noBorders,
        verticalAlign: VerticalAlign.TOP,
        children,
      })],
    })],
  })];
}

// ============ 正文工具 ============
const h1 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_1, spacing: { before: 400, after: 240, line: 312 },
  children: [new TextRun({ text, bold: true, size: 32, color: P.table.headerBg, font: FONT_HEAD })],
});
const h2 = (text) => new Paragraph({
  heading: HeadingLevel.HEADING_2, spacing: { before: 320, after: 180, line: 312 },
  children: [new TextRun({ text, bold: true, size: 26, color: TEXT, font: FONT_HEAD })],
});
const body = (text, opts = {}) => new Paragraph({
  spacing: { line: 312, after: 120 }, indent: opts.noIndent ? undefined : { firstLine: 420 },
  children: [new TextRun({ text, size: 22, color: TEXT, font: FONT_BODY })],
});
const bullet = (text) => new Paragraph({
  spacing: { line: 312, after: 80 }, indent: { left: 420 },
  children: [new TextRun({ text: "▸ " + text, size: 22, color: TEXT, font: FONT_BODY })],
});
const code = (text) => new Paragraph({
  spacing: { line: 312, after: 100 }, indent: { left: 600 },
  shading: { type: ShadingType.CLEAR, fill: P.table.surface },
  children: [new TextRun({ text, size: 20, color: TEXT, font: { ascii: "Courier New", eastAsia: "Microsoft YaHei" } })],
});
const caption = (text) => new Paragraph({
  alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200, line: 312 },
  children: [new TextRun({ text, size: 18, color: MUTED, font: FONT_BODY })],
});

function mkTable(headers, rows, widths) {
  const mkCell = (text, isHeader, w) => new TableCell({
    width: w ? { size: w, type: WidthType.PERCENTAGE } : undefined,
    shading: { type: ShadingType.CLEAR, fill: isHeader ? P.table.headerBg : "FFFFFF" },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({
      spacing: { line: 312 },
      children: [new TextRun({ text: String(text), size: 20, bold: isHeader, color: isHeader ? P.table.headerText : TEXT, font: FONT_BODY })],
    })],
  });
  return new Table({
    width: { size: 100, type: WidthType.PERCENTAGE },
    layout: TableLayoutType.FIXED,
    borders: {
      top: { style: BorderStyle.SINGLE, size: 6, color: P.table.accentLine },
      bottom: { style: BorderStyle.SINGLE, size: 6, color: P.table.accentLine },
      left: NB, right: NB,
      insideHorizontal: { style: BorderStyle.SINGLE, size: 2, color: P.table.innerLine },
      insideVertical: { style: BorderStyle.SINGLE, size: 2, color: P.table.innerLine },
    },
    rows: [
      new TableRow({ tableHeader: true, cantSplit: true, children: headers.map((t, i) => mkCell(t, true, widths?.[i])) }),
      ...rows.map((r, ri) => new TableRow({
        cantSplit: true,
        children: r.map((t, i) => new TableCell({
          width: widths?.[i] ? { size: widths[i], type: WidthType.PERCENTAGE } : undefined,
          shading: { type: ShadingType.CLEAR, fill: ri % 2 === 1 ? P.table.surface : "FFFFFF" },
          margins: { top: 80, bottom: 80, left: 120, right: 120 },
          verticalAlign: VerticalAlign.CENTER,
          children: [new Paragraph({ spacing: { line: 312 }, children: [new TextRun({ text: String(t), size: 20, color: TEXT, font: FONT_BODY })] })],
        })),
      })),
    ],
  });
}

function img(file, capText, maxW = 600) {
  const buf = fs.readFileSync(path.join(ASSETS, file));
  const dim = imageSize(buf);
  const w = Math.min(maxW, 600);
  const h = Math.round(w * dim.height / dim.width);
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER, spacing: { before: 160, after: 40 },
      children: [new ImageRun({ type: "png", data: buf, transformation: { width: w, height: h } })],
    }),
    caption(capText),
  ];
}

// ============ 正文内容 ============
const bodyChildren = [];

// 1 系统概述
bodyChildren.push(h1("1  系统概述"));
bodyChildren.push(body("光伏气候效应模拟系统（PV Climate Simulation System，版本 2.0）是一款基于零维能量平衡模型（0D-EBM）的光伏建设气候效应评估软件。系统通过可视化大屏展示高反射光伏（HR-PV）部署对全球气候的影响，支持参数配置、实时计算、多情景温升预测、历史记录管理与大模型智能分析报告等功能。"));
bodyChildren.push(h2("1.1  功能总览"));
bodyChildren.push(mkTable(["模块", "功能说明"], [
  ["仪表板", "参数配置（光伏/地表/气候）、3D 地球可视化、计算指标展示"],
  ["模拟", "开始模拟、计算引擎五阶段展示、多情景温升对比（2020-2100）、AI 分析报告"],
  ["历史", "计算记录管理、方案对比、JSON/CSV 导出"],
  ["设置", "界面语言（中/英）、主题（深色科技/浅色）切换"],
], [20, 80]));
bodyChildren.push(h2("1.2  技术特点"));
bodyChildren.push(bullet("真实物理计算：CODATA 2018 标准物理常数与 IPCC AR5 气候数据；"));
bodyChildren.push(bullet("两屏联动：第一屏参数即第二屏计算输入，单点精算与情景轨迹严格同源；"));
bodyChildren.push(bullet("多情景预测：下垫面（陆地/海洋）× 政策情景（当前政策/2070碳中和）四情景对比；"));
bodyChildren.push(bullet("AI 分析：接入 DeepSeek 大模型，自动生成七章节结构化分析报告；"));
bodyChildren.push(bullet("双存储：MySQL 数据库优先、浏览器 localStorage 兜底，离线可用。"));

// 2 运行环境与启动
bodyChildren.push(h1("2  运行环境与安装启动"));
bodyChildren.push(h2("2.1  环境要求"));
bodyChildren.push(mkTable(["项目", "要求"], [
  ["操作系统", "Windows / macOS / Linux"],
  ["Node.js", "16 及以上版本（仅开发运行需要）"],
  ["Python", "3.9 及以上（可选，用于后端计算服务）"],
  ["MySQL", "可选（数据库存储；不安装时自动使用本地存储）"],
  ["浏览器", "Chrome / Edge / Firefox 现代浏览器"],
], [25, 75]));
bodyChildren.push(h2("2.2  启动方式"));
bodyChildren.push(body("前端开发服务器（必需）：", { noIndent: true }));
bodyChildren.push(code("cd huaneng2 && npm install && npm run dev"));
bodyChildren.push(body("启动后访问 http://localhost:3010/pv-climate-simulation/ 。端口固定为 3010（vite.config.js 中 strictPort 配置），被占用时会直接报错提示。"));
bodyChildren.push(body("数据库环境（可选）：双击项目根目录 start_database.bat，一键启动 MySQL 服务、数据服务（端口 5000）与 EBM 计算服务（端口 8001）。"));
bodyChildren.push(h2("2.3  DeepSeek API Key 配置（AI 报告功能）"));
bodyChildren.push(body("在项目根目录 .env 文件中配置（该文件已被 gitignore 忽略，不会提交到仓库）：", { noIndent: true }));
bodyChildren.push(code("VITE_DEEPSEEK_API_KEY=sk-xxxxxxxx"));
bodyChildren.push(body("修改后需重启开发服务器生效。Key 仅保存在本机，界面不显示。"));

// 3 系统架构
bodyChildren.push(h1("3  系统架构"));
bodyChildren.push(body("系统采用 B/S 架构，由三个服务组成：前端可视化应用（Vue 3 + Vite，端口 3010）、EBM 精确计算服务（Python FastAPI，端口 8001，可选）、数据服务（Python Flask + MySQL，端口 5000，可选）。计算服务不在线时自动使用前端内置的解析平衡模型，功能完整可用。"));
bodyChildren.push(body("数据流向为：参数输入 → 计算引擎 → 结果存储 → 可视化展示。存储采用双写策略：先写 localStorage 保证离线可用，数据库在线时异步同步至 MySQL 并回填记录编号。"));
bodyChildren.push(...img("dashboard.png", "图 3-1  系统主界面（仪表板）"));

// 4 界面与功能
bodyChildren.push(h1("4  界面与功能说明"));
bodyChildren.push(h2("4.1  仪表板（第一屏）"));
bodyChildren.push(body("左侧为物理计算参数面板，中部为 3D 地球可视化，右侧为模拟计算数据面板。"));
bodyChildren.push(body("参数面板包括四组参数：", { noIndent: true }));
bodyChildren.push(bullet("光伏系统参数：面板反照率（0-1）、覆盖面积（万km²，0-510）、转化效率、面板类型下拉（传统光伏/HR-PV/镜面，选择后自动填充反照率与效率）；"));
bodyChildren.push(bullet("地表反照率参数：陆地反照率、海洋反照率、地表类型预设（沙漠/草原/森林/城市，联动陆地反照率）；"));
bodyChildren.push(bullet("气候参数：CO₂ 浓度（280-1000 ppm）、气候情景预设、初始地表温度；"));
bodyChildren.push(bullet("模拟控制参数：模拟年数。"));
bodyChildren.push(body("点击面板底部「运行计算」按钮触发一次完整计算，结果自动保存至历史记录。右侧指标面板显示五个指标卡片：表面温度变化 ΔTs、等效辐射强迫 ΔF、净辐射平衡 Rn、外逸长波辐射变化 ΔOLR、年发电量，均保留四位小数并标注推导公式。"));
bodyChildren.push(h2("4.2  模拟页（第二屏）"));
bodyChildren.push(body("模拟页按「开始模拟 → 查看结果 → 生成分析」的流程组织，刚进入页面时结果区隐藏，点击开始模拟后才展示。"));
bodyChildren.push(h2("4.2.1  模拟控制条"));
bodyChildren.push(body("顶部控制条提供六个可编辑参数（面板反照率、转化效率、覆盖面积、陆地反照率、模拟年数、CO₂ 浓度），与第一屏参数双向实时同步。修改后点击「开始模拟」按钮，系统执行真实计算并以进度面板展示约五秒的计算过程（进度条、六步骤清单、毫秒级时间戳日志），完成后展示下方三个结果区块。"));
bodyChildren.push(h2("4.2.2  计算引擎中心"));
bodyChildren.push(body("以五阶段流水线展示计算过程：能量平衡计算 → 光学特性计算 → 温升计算 → 减排计算 → 综合评估。每个阶段卡片包含状态徽章（待命/计算中/完成）、迷你图表与三项 KPI，中间结果全程透明，避免黑箱。", { noIndent: true }));
bodyChildren.push(...img("engine.png", "图 4-1  计算引擎中心"));
bodyChildren.push(h2("4.2.3  多情景温升对比"));
bodyChildren.push(body("2×2 四子图展示 2020-2100 年全球温升轨迹：上排为当前政策路径情景，下排为 2070 年实现碳中和情景（温度停止上升）；左列为陆地下垫面、右列为海洋。控制区提供铺设面积滑块（50-400 万km²）与建设工期下拉框（40-90 年），四张子图联动重算。"));
bodyChildren.push(body("每张子图包含四条曲线：基线（当前政策或碳中和路径）、传统光伏（反照率 0.16/效率 23%）、HR-PV 绿线（取第一屏当前参数，实时联动）、镜面材料（0.95/0%），并标注 2℃ 与 1.5℃ 温控目标线及各曲线 2100 年落点。", { noIndent: true }));
bodyChildren.push(...img("scenario_v3.png", "图 4-2  多情景温升对比（上排当前政策，下排 2070 碳中和）"));
bodyChildren.push(h2("4.2.4  AI 分析报告"));
bodyChildren.push(body("点击「生成分析报告」，系统将当前参数、单点计算结果与四子图情景数据打包发送至 DeepSeek 大模型，自动生成七章节中文分析报告（摘要、能量平衡、反照率效应、温度变化、CO₂ 减排、多情景对比、结论与建议），支持复制与导出 Markdown 文件。报告基于生成时刻的计算快照，参数重算后自动提示重新生成。"));
bodyChildren.push(h2("4.3  历史记录"));
bodyChildren.push(body("每次正式计算自动保存一条记录，包含完整参数快照与全部结果。历史页支持筛选、对比、收藏、删除，并可导出 JSON/CSV 格式。"));
bodyChildren.push(h2("4.4  设置"));
bodyChildren.push(body("支持中英文界面切换与深色科技/浅色主题切换，即时生效。"));

// 5 参数体系
bodyChildren.push(h1("5  参数体系"));
bodyChildren.push(h2("5.1  三档材料参数"));
bodyChildren.push(mkTable(["材料类型", "反照率", "转化效率", "特点"], [
  ["镜面材料", "0.95", "0%", "纯反射、不发电"],
  ["HR-PV 高反射光伏", "0.60", "20%", "反射+发电双重效应（默认）"],
  ["传统光伏", "0.16", "23%", "以碳减排为主"],
], [28, 16, 16, 40]));
bodyChildren.push(h2("5.2  下垫面参数"));
bodyChildren.push(mkTable(["下垫面", "反照率", "年辐照度（kWh/m²）"], [
  ["陆地（随第一屏输入）", "0.15-0.40", "1650"],
  ["海洋（固定）", "0.081", "1250"],
], [40, 30, 30]));
bodyChildren.push(h2("5.3  模型校准系数"));
bodyChildren.push(mkTable(["系数", "取值", "含义"], [
  ["λ 气候敏感度", "0.81 K/(W/m²)", "ECS 3℃ ÷ 3.7 W/m²"],
  ["C_CARBON", "1.4 ℃/单位效率", "碳减排降温系数（200万km²校准点）"],
  ["SRM_DERATE", "0.55", "反射工程折减（污损/角度/间隙）"],
  ["政策基线", "1.2→2.2℃", "2020→2100 双锚点微凹插值"],
], [30, 26, 44]));

// 6 计算模型
bodyChildren.push(h1("6  计算模型说明"));
bodyChildren.push(h2("6.1  基准平衡温度"));
bodyChildren.push(body("基于零维能量平衡方程（Mann et al. 2014 框架）：", { noIndent: true }));
bodyChildren.push(code("T = [ (S₀/4)(1−αp) + 5.35·ln(C/C₀) − 210.2 ] / 2.15"));
bodyChildren.push(body("其中行星反照率 αp 由 Hyde 公式与海陆加权得到：αp = 0.248 + 0.425×(0.29·α陆 + 0.71·α海)。"));
bodyChildren.push(h2("6.2  光伏双重效应"));
bodyChildren.push(body("SRM 反射降温（瞬时效应）：", { noIndent: true }));
bodyChildren.push(code("ΔT_SRM = −λ·(S₀/4)·max(0, αPV−α地表)·覆盖率 × 0.55"));
bodyChildren.push(body("碳减排降温（累计效应，随工期累积）：", { noIndent: true }));
bodyChildren.push(code("ΔT_CO2 = −1.4·η·min(累计装机·年/基准, 1.3)·(辐照度/1650)"));
bodyChildren.push(body("总温度变化 ΔT = ΔT_SRM + ΔT_CO2。等效辐射强迫 ΔF = ΔT/λ；ΔOLR = 2.15×ΔT；CO₂ 减排量由碳减排降温反解辐射强迫得到。"));
bodyChildren.push(h2("6.3  多情景模型"));
bodyChildren.push(body("情景曲线 = 基线(t) − SRM(t) − 碳减排(t)。铺设面积自 2020 年起按所选工期线性爬坡；碳中和情景下基线在 2070 年值处走平。默认参数（HR-PV 0.6/0.2、200万km²、80年工期、陆地）下，绿线 2100 年落点约 1.77℃。"));
bodyChildren.push(h2("6.4  模型常数表"));
bodyChildren.push(mkTable(["常数", "取值", "来源"], [
  ["S₀ 太阳常数", "1361 W/m²", "CODATA 2018"],
  ["CE 地球系统热容量", "2.08×10⁸ J/(m²·K)", "Mann et al. 2014"],
  ["A / B 长波参数化", "210.2 W/m² / 2.15 W/(m²·K)", "Budyko 型"],
  ["CO₂ 辐射强迫系数", "5.35 W/m²", "IPCC AR5"],
  ["C₀ 参考CO₂浓度", "280 ppm", "前工业化水平"],
], [34, 33, 33]));

// 7 数据存储
bodyChildren.push(h1("7  数据存储与导出"));
bodyChildren.push(body("保存策略：每次正式计算先写入浏览器 localStorage（离线可用），检测到数据库服务在线时异步同步至 MySQL（pv_climate_simulation 库，11 张表）并回填记录编号。读取时合并两侧记录，删除时双侧同步。"));
bodyChildren.push(body("导出：历史页支持单条或多条记录导出为 JSON / CSV；参数面板支持当前参数导出为 JSON 配置；AI 报告支持导出 Markdown 文件。"));

// 8 FAQ
bodyChildren.push(h1("8  常见问题"));
bodyChildren.push(mkTable(["问题", "解答"], [
  ["页面打不开 / 端口报错", "确认开发服务器已启动且使用 3010 端口地址；端口被占用时按报错提示处理"],
  ["AI 报告提示 Key 无效", "检查 .env 中 VITE_DEEPSEEK_API_KEY 是否正确，修改后重启开发服务器"],
  ["数据库相关功能不可用", "双击 start_database.bat 启动数据库环境；不启动不影响其他功能"],
  ["两屏数字是否一致", "是。第一屏 ΔT 与第二屏绿线（当前政策·所选工期）满铺口径按同一公式计算，逐位一致"],
  ["计算结果会丢失吗", "不会。结果保存于浏览器本地，建议定期用导出功能备份"],
], [34, 66]));

// 9 附录
bodyChildren.push(h1("9  附录：项目文件结构"));
bodyChildren.push(code("huaneng2/\n├── src/                    # 前端源码\n│   ├── components/         # Vue 组件（仪表板/模拟页/历史/设置等）\n│   ├── composables/        # 全局模拟状态（useSimulation）\n│   ├── services/           # API 服务与统一数据服务\n│   ├── utils/              # 情景模型、本地存储等工具\n│   └── styles/             # 全局样式\n├── backend/                # Python 后端（EBM计算 / MySQL API）\n├── database/               # 数据库结构与初始化脚本\n├── .env                    # DeepSeek API Key 配置\n├── start_database.bat      # 数据库环境一键启动\n└── vite.config.js          # 构建配置（端口 3010）"));

// ============ 组装文档 ============
const pageMargin = { top: 1440, bottom: 1440, left: 1440, right: 1440 };
const footerArabic = new Footer({
  children: [new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: MUTED, font: { ascii: "Arial" } })],
  })],
});

const doc = new Document({
  creator: "En-Cn 研究团队",
  title: "光伏气候效应模拟系统软件说明文档",
  styles: {
    default: {
      document: { run: { font: FONT_BODY, size: 22, color: TEXT } },
    },
  },
  sections: [
    // 封面（无页码）
    {
      properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 0, bottom: 0, left: 0, right: 0 } } },
      children: buildCoverR1({
        title: "光伏气候效应模拟系统软件说明文档",
        subtitle: "基于零维能量平衡模型的光伏建设气候效应评估与可视化预测平台",
        englishLabel: "SOFTWARE USER MANUAL",
        metaLines: ["产品名称：光伏气候效应模拟大屏系统", "当前版本：V2.0.0", "编制日期：2026 年 11 月"],
        footerLeft: "PV CLIMATE SIMULATION SYSTEM", footerRight: "V2.0.0",
        palette: P,
      }),
    },
    // 目录（罗马页码）
    {
      properties: { page: { margin: pageMargin, pageNumbers: { start: 1, formatType: NumberFormat.UPPER_ROMAN } } },
      children: [
        new Paragraph({
          alignment: AlignmentType.CENTER, spacing: { before: 480, after: 360 },
          children: [new TextRun({ text: "目  录", bold: true, size: 32, font: FONT_HEAD, color: TEXT })],
        }),
        new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" }),
        new Paragraph({
          spacing: { before: 200 },
          children: [new TextRun({ text: "注：本目录由域代码生成。编辑文档后请右键目录并选择「更新域」以刷新页码。", italics: true, size: 18, color: "888888", font: FONT_BODY })],
        }),
        new Paragraph({ children: [new PageBreak()] }),
      ],
    },
    // 正文（阿拉伯页码从1开始）
    {
      properties: { page: { margin: pageMargin, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
      headers: {
        default: new Header({
          children: [new Paragraph({
            alignment: AlignmentType.RIGHT,
            border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: P.table.innerLine, space: 4 } },
            children: [new TextRun({ text: "光伏气候效应模拟系统 · 软件说明文档", size: 16, color: MUTED, font: FONT_BODY })],
          })],
        }),
      },
      footers: { default: footerArabic },
      children: bodyChildren,
    },
  ],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync("D:/华能/光伏气候效应模拟系统软件说明文档.docx", buf);
  console.log("DOCX DONE");
});
