const pptxgen = require("pptxgenjs");
const path = require("path");

const A = "D:/vue_project/huaneng2/ppt_assets";

// ============ 调色板：白底浅色学术风 ============
const BG = "FFFFFF";      // 白色背景
const PANEL = "F4F8FC";   // 浅面板
const PANEL2 = "EAF1F8";  // 面板亮一档
const HILITE = "E1F0FA";  // 重点底色（浅蓝）
const CYAN = "0077B6";    // 主色（深海蓝，白底可读）
const BLUE = "3D8FD1";    // 次色
const GREEN = "00875A";   // 强调（降温/收益）
const ORANGE = "C96A12";  // 警示/传统
const RED = "C0392B";     // 升温/风险
const TEXT = "16233A";    // 主文字
const MUTED = "5D6C86";   // 次文字
const LINE = "D7E0EC";    // 分隔线

const FONT = "微软雅黑";
const W = 13.33, H = 7.5, M = 0.6;

let p = new pptxgen();
p.layout = "LAYOUT_WIDE";
p.author = "En-Cn 研究团队";
p.title = "高反射光伏与气候变化关联性预测研究";

const bu = () => ({ code: "25B8", indent: 12 });
const newSlide = () => { const s = p.addSlide(); s.background = { color: BG }; return s; };

function pageTitle(s, kicker, title) {
  s.addText(kicker, { x: M, y: 0.42, w: 8, h: 0.32, fontSize: 13, fontFace: "Arial", color: CYAN, charSpacing: 4, margin: 0 });
  s.addText(title, { x: M, y: 0.74, w: W - 2 * M, h: 0.62, fontSize: 30, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
}
function card(s, x, y, w, h, fill = PANEL) {
  s.addShape(p.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, rectRadius: 0.08, line: { color: LINE, width: 0.75 } });
}
// 截图（深色系统界面）加白色衬底与边框
function shot(s, file, x, y, w, h) {
  s.addShape(p.shapes.ROUNDED_RECTANGLE, { x: x - 0.06, y: y - 0.06, w: w + 0.12, h: h + 0.12, fill: { color: "FFFFFF" }, rectRadius: 0.06, line: { color: LINE, width: 1 }, shadow: { type: "outer", color: "9AB0CC", blur: 7, offset: 2, angle: 45, opacity: 0.35 } });
  s.addImage({ path: path.join(A, file), x, y, w, h, sizing: { type: "cover", w, h } });
}

// ============ S1 封面 ============
(() => {
  const s = newSlide();
  s.addShape(p.shapes.OVAL, { x: 9.4, y: -2.4, w: 6.2, h: 6.2, fill: { color: PANEL }, line: { color: LINE, width: 1 } });
  s.addShape(p.shapes.OVAL, { x: 10.6, y: -1.2, w: 3.8, h: 3.8, fill: { color: PANEL2 }, line: { color: BLUE, width: 1 } });
  s.addShape(p.shapes.OVAL, { x: 11.7, y: -0.1, w: 1.6, h: 1.6, fill: { color: CYAN, transparency: 20 } });
  s.addShape(p.shapes.OVAL, { x: -1.8, y: 5.2, w: 4.6, h: 4.6, fill: { color: PANEL }, line: { color: LINE, width: 1 } });

  s.addText("HR-PV × CLIMATE PREDICTION", { x: M, y: 1.7, w: 9, h: 0.4, fontSize: 14, fontFace: "Arial", color: CYAN, charSpacing: 5, margin: 0 });
  s.addText("高反射光伏与气候变化\n关联性预测研究", { x: M, y: 2.15, w: 10.5, h: 2.2, fontSize: 48, fontFace: FONT, bold: true, color: TEXT, lineSpacingMultiple: 1.15, margin: 0 });
  s.addText("基于双尺度能量平衡模型的评估体系与可视化预测系统", { x: M, y: 4.45, w: 10, h: 0.5, fontSize: 18, fontFace: FONT, color: MUTED, margin: 0 });
  s.addShape(p.shapes.LINE, { x: M, y: 5.35, w: 3.2, h: 0, line: { color: CYAN, width: 2 } });
  s.addText("研究汇报  |  2026.11", { x: M, y: 5.55, w: 6, h: 0.4, fontSize: 14, fontFace: FONT, color: MUTED, margin: 0 });
})();

// ============ S2 研究背景 ============
(() => {
  const s = newSlide();
  pageTitle(s, "01 · BACKGROUND", "研究背景：温控目标倒逼与 SRM 困境");
  card(s, M, 1.75, 3.9, 4.9, HILITE);
  s.addText("429", { x: M, y: 2.6, w: 3.9, h: 1.1, fontSize: 56, fontFace: "Arial", bold: true, color: RED, align: "center", margin: 0 });
  s.addText("大气 CO₂ 浓度（ppm，2026）", { x: M, y: 3.75, w: 3.9, h: 0.35, fontSize: 13, fontFace: FONT, bold: true, color: TEXT, align: "center", margin: 0 });
  s.addText("工业化前 280ppm 的 1.53 倍", { x: M, y: 4.12, w: 3.9, h: 0.3, fontSize: 11, fontFace: FONT, color: MUTED, align: "center", margin: 0 });

  card(s, M + 4.2, 1.75, 4.3, 4.9);
  s.addText("主流 SRM 路径的两难", { x: M + 4.5, y: 2.0, w: 3.8, h: 0.4, fontSize: 17, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  s.addText([
    { text: "平流层注入 SO₂ / CaCO₃ 气溶胶反射阳光", options: { bullet: bu(), breakLine: true } },
    { text: "缺乏直接商业驱动力，无人付费", options: { bullet: bu(), breakLine: true } },
    { text: "存在环境灾难风险（哈佛实验被取消）", options: { bullet: bu() } },
  ], { x: M + 4.5, y: 2.55, w: 3.75, h: 1.7, fontSize: 14, fontFace: FONT, color: TEXT, paraSpaceAfter: 10, margin: 0 });

  card(s, M + 8.7, 1.75, W - 2 * M - 8.7, 4.9);
  s.addText("气候工程应具备的四大特征", { x: M + 9.0, y: 2.0, w: 3.3, h: 0.4, fontSize: 17, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  const feats = [["规模性", "百万km²级"], ["可监测", "卫星+地面"], ["可逆", "可拆除回收"], ["可商业化", "发电+反射收益"]];
  feats.forEach((f, i) => {
    s.addText(String(i + 1).padStart(2, "0"), { x: M + 9.0, y: 2.55 + i * 1.02, w: 0.7, h: 0.5, fontSize: 20, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
    s.addText(f[0], { x: M + 9.7, y: 2.55 + i * 1.02, w: 1.6, h: 0.35, fontSize: 15, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
    s.addText(f[1], { x: M + 9.7, y: 2.9 + i * 1.02, w: 3.0, h: 0.3, fontSize: 11, fontFace: FONT, color: MUTED, margin: 0 });
  });
  s.addText("来源：En-Cn 能源-气候一体化工程研究方案（2026-7）；IPCC AR5", { x: M, y: 6.85, w: 9, h: 0.3, fontSize: 10, fontFace: FONT, color: MUTED, margin: 0 });
})();

// ============ S3 问题提出 ============
(() => {
  const s = newSlide();
  pageTitle(s, "02 · PROBLEM", "传统光伏的「增温悖论」");
  card(s, M, 1.75, 5.9, 2.3);
  s.addText("1.6 TW", { x: M + 0.3, y: 1.95, w: 2.6, h: 0.7, fontSize: 34, fontFace: "Arial", bold: true, color: BLUE, align: "center", margin: 0 });
  s.addText("全球光伏装机", { x: M + 0.3, y: 2.68, w: 2.6, h: 0.3, fontSize: 13, fontFace: FONT, bold: true, color: TEXT, align: "center", margin: 0 });
  s.addText("占地约 15,000 km²", { x: M + 0.3, y: 2.98, w: 2.6, h: 0.28, fontSize: 11, fontFace: FONT, color: MUTED, align: "center", margin: 0 });
  s.addText("<16%", { x: M + 3.0, y: 1.95, w: 2.6, h: 0.7, fontSize: 34, fontFace: "Arial", bold: true, color: ORANGE, align: "center", margin: 0 });
  s.addText("面板反射率", { x: M + 3.0, y: 2.68, w: 2.6, h: 0.3, fontSize: 13, fontFace: FONT, bold: true, color: TEXT, align: "center", margin: 0 });
  s.addText("大部分阳光转化为热", { x: M + 3.0, y: 2.98, w: 2.6, h: 0.28, fontSize: 11, fontFace: FONT, color: MUTED, align: "center", margin: 0 });

  card(s, M, 4.25, 5.9, 2.3, PANEL2);
  s.addText("文献报道：传统光伏电站导致局地温升", { x: M + 0.3, y: 4.5, w: 5.3, h: 0.4, fontSize: 15, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  s.addText("1.3 ~ 2.5 ℃", { x: M + 0.3, y: 4.95, w: 5.3, h: 0.8, fontSize: 40, fontFace: "Arial", bold: true, color: RED, margin: 0 });
  s.addText("能源清洁化与环境温升化的潜在矛盾", { x: M + 0.3, y: 5.8, w: 5.3, h: 0.35, fontSize: 12, fontFace: FONT, color: MUTED, margin: 0 });

  card(s, M + 6.2, 1.75, W - 2 * M - 6.2, 4.8, HILITE);
  s.addText("核心科学问题", { x: M + 6.5, y: 2.05, w: 5.5, h: 0.4, fontSize: 16, fontFace: FONT, color: CYAN, charSpacing: 3, margin: 0 });
  s.addText("能否让光伏面板在保持发电的同时，\n把非发电波段的阳光反射回太空，\n兼具碳减排与辐射管理（SRM）双重效应？", { x: M + 6.5, y: 2.55, w: 5.8, h: 1.8, fontSize: 19, fontFace: FONT, bold: true, color: TEXT, lineSpacingMultiple: 1.35, margin: 0 });
  s.addShape(p.shapes.LINE, { x: M + 6.5, y: 4.6, w: 2.4, h: 0, line: { color: CYAN, width: 1.5 } });
  s.addText("高反射光伏 HR-PV：反射降温 + 绿电减排\n能源-气候一体化技术路径", { x: M + 6.5, y: 4.8, w: 5.8, h: 0.9, fontSize: 15, fontFace: FONT, color: GREEN, lineSpacingMultiple: 1.3, margin: 0 });
})();

// ============ S4 国内外研究现状·观测与模拟 ============
(() => {
  const s = newSlide();
  pageTitle(s, "03 · REVIEW I", "国内外研究现状：热环境效应与气候模拟");

  card(s, M, 1.75, 6.4, 4.95);
  s.addText("光伏电站局地温度效应 · 文献观测值（℃）", { x: M + 0.25, y: 1.95, w: 5.8, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  s.addChart(p.charts.BAR, [{
    name: "温度变化",
    labels: ["文献综述·传统光伏上限", "红岩电站·白天1.5m", "地中海电站·冬季", "地中海电站·秋季", "本模型·荒漠基准"],
    values: [2.5, 1.38, 2.08, -4.15, 0.55],
  }], {
    x: M + 0.2, y: 2.35, w: 6.0, h: 4.1, barDir: "bar",
    chartColors: [RED, RED, RED, GREEN, BLUE],
    chartArea: { fill: { color: PANEL } }, plotArea: { fill: { color: PANEL } },
    catAxisLabelColor: TEXT, valAxisLabelColor: MUTED,
    catAxisLabelFontFace: FONT, catAxisLabelFontSize: 11,
    valGridLine: { color: LINE, size: 0.5 }, catGridLine: { style: "none" },
    showValue: true, dataLabelColor: TEXT, dataLabelFontSize: 11, dataLabelPosition: "outEnd",
    showLegend: false, valAxisMinVal: -5, valAxisMaxVal: 3,
    catAxisLineColor: LINE, valAxisLineColor: LINE,
  });

  const items = [
    ["热环境效应观测", "欧美与国内电站实测：白天升温、季节分异显著；干旱区感热占比高，传统光伏更易增温", RED],
    ["光学选择性材料", "Wang & Shi 理想涂层设计（可见高透/红外高反）；Shen 等 Cs₀.₃₃WO₃/ATO 纳米涂层制备与调控", ORANGE],
    ["气候模拟工具", "Mann et al.(2014) 零维 EBM；Ziegler et al.(2021) TransEBM 二维模式；SRM 评估框架起步", BLUE],
  ];
  items.forEach((it, i) => {
    const y = 1.75 + i * 1.7;
    card(s, M + 6.7, y, W - 2 * M - 6.7, 1.55);
    s.addText(it[0], { x: M + 7.0, y: y + 0.16, w: 5.2, h: 0.36, fontSize: 15, fontFace: FONT, bold: true, color: it[2], margin: 0 });
    s.addText(it[1], { x: M + 7.0, y: y + 0.56, w: 5.35, h: 0.9, fontSize: 12, fontFace: FONT, color: TEXT, lineSpacingMultiple: 1.25, margin: 0 });
  });
  s.addText("来源：技术研究报告第2章文献综述（Barron-Gafford 2016；Shen 2019；Mann 2014；Ziegler 2021 等）", { x: M, y: 6.85, w: 11, h: 0.3, fontSize: 10, fontFace: FONT, color: MUTED, margin: 0 });
})();

// ============ S5 国内现状与研究不足 ============
(() => {
  const s = newSlide();
  pageTitle(s, "04 · REVIEW II", "国内研究进展与现有研究不足");

  card(s, M, 1.75, 6.4, 4.95);
  s.addText("国内研究进展", { x: M + 0.3, y: 1.95, w: 4, h: 0.4, fontSize: 16, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  const domestic = [
    ["西北电站观测", "红岩等大型电站实测白天 1.5m 高度最大升温 1.38℃，夜间不显著"],
    ["选择性反射薄膜", "中国钢研 2022「悬赏征算」：350–1100nm 透过 / 其余波段高反射的膜系设计"],
    ["En-Cn 联合研究", "华能·钢研·中科院大气所·北师大 2022–2026 系列项目：材料—模拟—工程一体化"],
    ["高反射镀膜制备", "Cs₀.₃₃WO₃/ATO 复合涂层：反射率 32%（传统2倍），远期目标 60%+、无稀有元素"],
  ];
  domestic.forEach((d, i) => {
    const y = 2.5 + i * 1.05;
    s.addText(String(i + 1).padStart(2, "0"), { x: M + 0.3, y, w: 0.6, h: 0.4, fontSize: 17, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
    s.addText(d[0], { x: M + 1.0, y: y + 0.02, w: 1.9, h: 0.35, fontSize: 13.5, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
    s.addText(d[1], { x: M + 3.0, y: y + 0.05, w: 3.5, h: 0.85, fontSize: 11.5, fontFace: FONT, color: MUTED, lineSpacingMultiple: 1.2, margin: 0 });
  });

  card(s, M + 6.7, 1.75, W - 2 * M - 6.7, 3.0);
  s.addText("现有研究不足", { x: M + 7.0, y: 1.95, w: 4, h: 0.38, fontSize: 15, fontFace: FONT, bold: true, color: RED, margin: 0 });
  s.addText([
    { text: "局地观测丰富，全球尺度定量评估稀缺", options: { bullet: bu(), breakLine: true } },
    { text: "组件光学特性与气候响应跨尺度耦合缺失", options: { bullet: bu(), breakLine: true } },
    { text: "缺少参数联动、情景可比的一体化预测工具", options: { bullet: bu() } },
  ], { x: M + 7.0, y: 2.4, w: 5.4, h: 1.9, fontSize: 13, fontFace: FONT, color: TEXT, paraSpaceAfter: 10, margin: 0 });

  card(s, M + 6.7, 5.0, W - 2 * M - 6.7, 1.7, HILITE);
  s.addText("本研究定位", { x: M + 7.0, y: 5.18, w: 4, h: 0.36, fontSize: 15, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  s.addText("构建「局地能量平衡 + 全球 EBM」双尺度耦合的关联性预测体系，并落地为参数联动、两屏一致的可视化预测系统", { x: M + 7.0, y: 5.58, w: 5.4, h: 1.0, fontSize: 12.5, fontFace: FONT, bold: true, color: TEXT, lineSpacingMultiple: 1.3, margin: 0 });
})();

// ============ S6 技术路线 ============
(() => {
  const s = newSlide();
  pageTitle(s, "05 · APPROACH", "研究内容与技术路线：双尺度耦合预测");
  const steps = [
    ["材料光学特性", "选择性反射膜\n350-1100nm 透过\n>1100nm 高反射"],
    ["局地能量平衡", "净辐射-感热-潜热\n-土壤通量四分量\n局地温升核算"],
    ["全球零维 EBM", "能量平衡方程\n行星反照率修正\nCO₂ 减排修正"],
    ["多情景预测", "2020-2100 演化\n四情景对比\n温控目标评估"],
    ["系统实现", "可视化预测系统\n参数联动计算\nAI 分析报告"],
  ];
  const bw = 2.25, gap = 0.22, y0 = 2.0;
  steps.forEach((st, i) => {
    const x = M + i * (bw + gap);
    card(s, x, y0, bw, 2.5, i === 4 ? HILITE : PANEL);
    s.addText(String(i + 1).padStart(2, "0"), { x: x + 0.18, y: y0 + 0.18, w: 1, h: 0.4, fontSize: 18, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
    s.addText(st[0], { x: x + 0.18, y: y0 + 0.62, w: bw - 0.36, h: 0.38, fontSize: 15, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
    s.addText(st[1], { x: x + 0.18, y: y0 + 1.05, w: bw - 0.36, h: 1.3, fontSize: 11.5, fontFace: FONT, color: MUTED, lineSpacingMultiple: 1.25, margin: 0 });
    if (i < 4) s.addText("→", { x: x + bw - 0.06, y: y0 + 0.95, w: 0.36, h: 0.5, fontSize: 20, fontFace: "Arial", color: CYAN, align: "center", margin: 0 });
  });
  card(s, M, 4.95, W - 2 * M, 1.6, PANEL2);
  s.addText("理论支撑", { x: M + 0.35, y: 5.15, w: 2, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  s.addText([
    { text: "地表能量平衡理论（Rn = H + LE + G）与组件光谱选择性模型", options: { bullet: bu(), breakLine: true } },
    { text: "Mann et al.(2014) 零维能量平衡模型 + Hyde 行星反照率参数化", options: { bullet: bu(), breakLine: true } },
    { text: "IPCC AR5 CO₂ 辐射强迫（5.35·ln(C/C₀)）；CODATA 2018 物理常数", options: { bullet: bu() } },
  ], { x: M + 0.35, y: 5.5, w: 11.5, h: 1.0, fontSize: 13.5, fontFace: FONT, color: TEXT, paraSpaceAfter: 6, margin: 0 });
})();

// ============ S7 理论基础① ============
(() => {
  const s = newSlide();
  pageTitle(s, "06 · THEORY I", "组件光学特性：选择性反射的物理设计");
  card(s, M, 1.75, 7.6, 2.6);
  s.addText("太阳光谱选择性响应（设计目标）", { x: M + 0.3, y: 1.95, w: 6, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  s.addShape(p.shapes.ROUNDED_RECTANGLE, { x: M + 0.3, y: 2.5, w: 3.4, h: 0.75, fill: { color: "E2F4EC" }, rectRadius: 0.06, line: { color: GREEN, width: 1 } });
  s.addText("350–1100 nm\n高透过 ≥85%（发电）", { x: M + 0.3, y: 2.52, w: 3.4, h: 0.72, fontSize: 12, fontFace: FONT, color: GREEN, align: "center", lineSpacingMultiple: 1.1, margin: 0 });
  s.addShape(p.shapes.ROUNDED_RECTANGLE, { x: M + 3.85, y: 2.5, w: 3.4, h: 0.75, fill: { color: HILITE }, rectRadius: 0.06, line: { color: CYAN, width: 1 } });
  s.addText(">1100 nm 红外波段\n高反射 ≥80%（降温）", { x: M + 3.85, y: 2.52, w: 3.4, h: 0.72, fontSize: 12, fontFace: FONT, color: CYAN, align: "center", lineSpacingMultiple: 1.1, margin: 0 });
  s.addText("硅基电池响应波段", { x: M + 0.3, y: 3.35, w: 3.4, h: 0.3, fontSize: 10, fontFace: FONT, color: MUTED, align: "center", margin: 0 });
  s.addText("反射回太空 → SRM 效应", { x: M + 3.85, y: 3.35, w: 3.4, h: 0.3, fontSize: 10, fontFace: FONT, color: MUTED, align: "center", margin: 0 });

  const mats = [
    ["镜面材料", "0.95 / 0%", "纯反射·不发电", CYAN],
    ["HR-PV 高反射光伏", "0.60 / 20%", "反射+发电（本研究对象）", GREEN],
    ["传统光伏", "0.16 / 23%", "以碳减排为主", ORANGE],
  ];
  s.addText("三档材料参数体系（反照率 / 转化效率）", { x: M + 8.0, y: 1.8, w: 4.6, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  mats.forEach((m, i) => {
    card(s, M + 8.0, 2.3 + i * 0.78, 4.65, 0.68, i === 1 ? HILITE : PANEL);
    s.addText(m[0], { x: M + 8.25, y: 2.42 + i * 0.78, w: 2.3, h: 0.32, fontSize: 13, fontFace: FONT, bold: true, color: m[3], margin: 0 });
    s.addText(m[1], { x: M + 8.25, y: 2.72 + i * 0.78, w: 2.3, h: 0.26, fontSize: 10, fontFace: "Arial", color: MUTED, margin: 0 });
    s.addText(m[2], { x: M + 10.4, y: 2.5 + i * 0.78, w: 2.2, h: 0.4, fontSize: 10.5, fontFace: FONT, color: TEXT, margin: 0 });
  });

  card(s, M, 4.6, 5.9, 2.0, PANEL2);
  s.addText("40℃环境下热管理对比", { x: M + 0.3, y: 4.78, w: 5.2, h: 0.32, fontSize: 13, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  s.addText([
    { text: "传统板温升 28–32℃，表面 70℃，实际效率跌至 18.7%", options: { bullet: bu(), breakLine: true } },
    { text: "HR-PV 温升仅 5–7℃，表面 47℃，实际效率 18.3%", options: { bullet: bu() } },
  ], { x: M + 0.3, y: 5.14, w: 5.35, h: 1.2, fontSize: 13, fontFace: FONT, color: TEXT, paraSpaceAfter: 8, margin: 0 });
  card(s, M + 6.2, 4.6, 6.45, 2.0, PANEL2);
  s.addText("材料约束：必须排除稀有元素", { x: M + 6.5, y: 4.78, w: 5.8, h: 0.32, fontSize: 13, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  s.addText("ITO 镀膜百万 km² 需铟 53 万吨，全球探明储量仅 1.6 万吨。远期目标：反射率 60%+、成本 <10 元/m²、不含稀有元素。", { x: M + 6.5, y: 5.14, w: 5.9, h: 1.2, fontSize: 13, fontFace: FONT, color: TEXT, lineSpacingMultiple: 1.3, margin: 0 });
})();

// ============ S8 理论基础② ============
(() => {
  const s = newSlide();
  pageTitle(s, "07 · THEORY II", "全球尺度：零维能量平衡模型（0D-EBM）");
  card(s, M, 1.75, 7.4, 1.75, HILITE);
  s.addText("dT/dt = [ (S₀/4)(1−αp) + 5.35·ln(C/C₀) − 210.2 − 2.15·T ] / C", { x: M + 0.3, y: 2.05, w: 6.9, h: 0.6, fontSize: 15, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
  s.addText("光伏双重修正项：行星反照率扰动 Δαp（SRM） + CO₂ 减排修正 ΔC（绿电替代）", { x: M + 0.3, y: 2.75, w: 6.9, h: 0.5, fontSize: 12.5, fontFace: FONT, color: MUTED, margin: 0 });
  card(s, M, 3.75, 7.4, 2.85);
  s.addText("模型常数（CODATA 2018 · IPCC AR5）", { x: M + 0.3, y: 3.95, w: 6, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  const rows = [
    ["S₀ 太阳常数", "1361 W/m²", "CE 热容量", "2.08e8 J/m²K"],
    ["A 长波常数", "210.2 W/m²", "B 敏感系数", "2.15 W/m²K"],
    ["CO₂ 强迫系数", "5.35 W/m²", "λ 气候敏感度", "0.81 K/W/m²"],
  ];
  rows.forEach((r, i) => {
    const y = 4.4 + i * 0.62;
    s.addText(r[0], { x: M + 0.35, y, w: 1.9, h: 0.35, fontSize: 12.5, fontFace: FONT, color: MUTED, margin: 0 });
    s.addText(r[1], { x: M + 2.3, y, w: 1.5, h: 0.35, fontSize: 12.5, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
    s.addText(r[2], { x: M + 4.0, y, w: 1.7, h: 0.35, fontSize: 12.5, fontFace: FONT, color: MUTED, margin: 0 });
    s.addText(r[3], { x: M + 5.75, y, w: 1.6, h: 0.35, fontSize: 12.5, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
  });
  card(s, M + 7.7, 1.75, W - 2 * M - 7.7, 4.85, PANEL);
  s.addText("地表→行星反照率映射", { x: M + 8.0, y: 2.0, w: 4, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  s.addText("αp = 0.248 + 0.425·αs\nαs = 0.29·α陆地 + 0.71·α海洋\nΔαs = (αPV − α地表) × 覆盖率", { x: M + 8.0, y: 2.45, w: 4.4, h: 1.3, fontSize: 13, fontFace: "Arial", color: CYAN, lineSpacingMultiple: 1.4, margin: 0 });
  s.addShape(p.shapes.LINE, { x: M + 8.0, y: 3.95, w: 4.0, h: 0, line: { color: LINE, width: 0.75 } });
  s.addText("求解方式", { x: M + 8.0, y: 4.1, w: 3, h: 0.32, fontSize: 13, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  s.addText([
    { text: "Euler / RK4 数值积分（弛豫时间 ≈3.1 年）", options: { bullet: bu(), breakLine: true } },
    { text: "解析平衡解（两屏一致性校验）", options: { bullet: bu(), breakLine: true } },
    { text: "收敛性分析与观测案例对照验证", options: { bullet: bu() } },
  ], { x: M + 8.0, y: 4.45, w: 4.4, h: 1.4, fontSize: 12.5, fontFace: FONT, color: TEXT, paraSpaceAfter: 7, margin: 0 });
})();

// ============ S9 参数体系 ============
(() => {
  const s = newSlide();
  pageTitle(s, "08 · PARAMETERS", "预测参数体系与模型校准");
  const cols = [
    ["输入层", ["面板反照率 αPV", "转化效率 η", "覆盖面积（万km²）", "陆地/海洋反照率", "CO₂ 浓度情景"], BLUE],
    ["模型层", ["λ = 0.81（ECS 3℃/3.7W/m²）", "碳减排系数 1.09（原型校准）", "SRM 工程折减上限 0.38", "政策基线 1.2→2.2℃", "建设工期 50/80 年"], CYAN],
    ["输出层", ["平衡温度与 ΔT", "等效辐射强迫 ΔF", "CO₂ 减排量（ppm）", "2100 温升轨迹", "四情景对比结论"], GREEN],
  ];
  cols.forEach((c, i) => {
    const x = M + i * 4.15;
    card(s, x, 1.8, 3.95, 4.0);
    s.addText(c[0], { x: x + 0.3, y: 2.05, w: 3.3, h: 0.4, fontSize: 17, fontFace: FONT, bold: true, color: c[2], margin: 0 });
    c[1].forEach((item, j) => {
      s.addText(item, { x: x + 0.3, y: 2.6 + j * 0.62, w: 3.4, h: 0.5, fontSize: 13, fontFace: FONT, color: TEXT, margin: 0 });
      if (j < c[1].length - 1) s.addShape(p.shapes.LINE, { x: x + 0.3, y: 3.08 + j * 0.62, w: 3.35, h: 0, line: { color: LINE, width: 0.5 } });
    });
  });
  s.addText("校准原则：绿线（HR-PV）2100 年落点对齐 En-Cn 原型图 ≈1.8℃，且综合降温优于纯镜面——发电碳减排正是 HR-PV 优于镜面的核心逻辑", { x: M, y: 6.1, w: W - 2 * M, h: 0.6, fontSize: 13, fontFace: FONT, color: MUTED, margin: 0 });
})();

// ============ S10 预测系统 ============
(() => {
  const s = newSlide();
  pageTitle(s, "09 · SYSTEM", "预测系统：B/S 三层架构与可视化大屏");
  shot(s, "dashboard.png", M, 1.85, 8.1, 5.06);
  const rx = M + 8.35, rw = W - 2 * M - 8.35;
  card(s, rx, 1.85, rw, 5.06);
  s.addText("系统构成", { x: rx + 0.25, y: 2.1, w: rw - 0.5, h: 0.35, fontSize: 15, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  s.addText([
    { text: "前端：Vue 3 可视化大屏", options: { bullet: bu(), breakLine: true } },
    { text: "计算服务：FastAPI EBM 引擎", options: { bullet: bu(), breakLine: true } },
    { text: "数据服务：MySQL + 本地双写", options: { bullet: bu(), breakLine: true } },
    { text: "DeepSeek 大模型分析报告", options: { bullet: bu() } },
  ], { x: rx + 0.25, y: 2.5, w: rw - 0.4, h: 1.9, fontSize: 12.5, fontFace: FONT, color: TEXT, paraSpaceAfter: 8, margin: 0 });
  s.addShape(p.shapes.LINE, { x: rx + 0.25, y: 4.5, w: rw - 0.5, h: 0, line: { color: LINE, width: 0.75 } });
  s.addText("两屏联动", { x: rx + 0.25, y: 4.65, w: rw - 0.5, h: 0.32, fontSize: 13, fontFace: FONT, bold: true, color: GREEN, margin: 0 });
  s.addText("第一屏参数即第二屏计算输入，单点精算与 2020–2100 情景轨迹严格同源对应", { x: rx + 0.25, y: 5.0, w: rw - 0.45, h: 1.6, fontSize: 12, fontFace: FONT, color: MUTED, lineSpacingMultiple: 1.3, margin: 0 });
})();

// ============ S11 计算引擎 ============
(() => {
  const s = newSlide();
  pageTitle(s, "10 · ENGINE", "计算引擎：五阶段流水线与实时联动");
  shot(s, "engine.png", M, 1.85, 8.2, 5.13);
  const rx = M + 8.45, rw = W - 2 * M - 8.45;
  card(s, rx, 1.85, rw, 5.13);
  s.addText("五阶段计算流水线", { x: rx + 0.25, y: 2.1, w: rw - 0.5, h: 0.35, fontSize: 15, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  ["能量平衡计算", "光学特性计算", "温升数值积分", "减排效应计算", "综合评估"].forEach((t, i) => {
    s.addText(String(i + 1).padStart(2, "0"), { x: rx + 0.25, y: 2.6 + i * 0.52, w: 0.55, h: 0.35, fontSize: 14, fontFace: "Arial", bold: true, color: GREEN, margin: 0 });
    s.addText(t, { x: rx + 0.85, y: 2.6 + i * 0.52, w: 2.8, h: 0.35, fontSize: 13, fontFace: FONT, color: TEXT, margin: 0 });
  });
  s.addShape(p.shapes.LINE, { x: rx + 0.25, y: 5.35, w: rw - 0.5, h: 0, line: { color: LINE, width: 0.75 } });
  s.addText("中间结果透明化：每阶段KPI与迷你图表实时展示，避免黑箱", { x: rx + 0.25, y: 5.5, w: rw - 0.45, h: 1.2, fontSize: 11.5, fontFace: FONT, color: MUTED, lineSpacingMultiple: 1.3, margin: 0 });
})();

// ============ S12 单点结果 ============
(() => {
  const s = newSlide();
  pageTitle(s, "11 · RESULTS", "单点预测结果（HR-PV 0.6/0.2 · 200万km² · 陆地 α0.35）");
  const items = [
    ["−0.4881 ℃", "全球平衡温度变化", "SRM −0.270 + 碳减排 −0.218", GREEN],
    ["−0.6026 W/m²", "等效辐射强迫 ΔF", "ΔT / λ，λ=0.81", CYAN],
    ["20.61 ppm", "CO₂ 减排量", "终态浓度 399.4 ppm", GREEN],
    ["405.3", "绿电年发电量（万亿kWh/年）", "碳减排效应的物理来源", CYAN],
  ];
  items.forEach((it, i) => {
    const x = M + i * 3.12;
    card(s, x, 2.1, 2.9, 2.9, i === 0 ? HILITE : PANEL);
    s.addText(it[0], { x: x + 0.15, y: 2.7, w: 2.6, h: 0.75, fontSize: 27, fontFace: "Arial", bold: true, color: it[3], align: "center", margin: 0 });
    s.addText(it[1], { x: x + 0.15, y: 3.5, w: 2.6, h: 0.6, fontSize: 13, fontFace: FONT, bold: true, color: TEXT, align: "center", margin: 0 });
    s.addText(it[2], { x: x + 0.15, y: 4.12, w: 2.6, h: 0.6, fontSize: 11, fontFace: FONT, color: MUTED, align: "center", margin: 0 });
  });
  card(s, M, 5.35, W - 2 * M, 1.3, PANEL2);
  s.addText([
    { text: "结论：该部署规模下光伏工程由「增温源」转变为「降温源」，净降温 0.49℃", options: { breakLine: true } },
    { text: "两屏一致性：第一屏 ΔT 与第二屏四线图绿线满铺降温量逐位相等（−0.4881℃）", options: {} },
  ], { x: M + 0.35, y: 5.55, w: 11.5, h: 0.95, fontSize: 14, fontFace: FONT, color: TEXT, lineSpacingMultiple: 1.35, margin: 0 });
})();

// ============ S13 多情景 ============
(() => {
  const s = newSlide();
  pageTitle(s, "12 · SCENARIOS", "多情景温升预测：2020–2100 演化轨迹");
  shot(s, "scenario.png", M, 1.85, 8.2, 5.13);
  const rx = M + 8.45, rw = W - 2 * M - 8.45;
  card(s, rx, 1.85, rw, 5.13);
  s.addText("四子图 = 下垫面 × 工期", { x: rx + 0.25, y: 2.1, w: rw - 0.5, h: 0.35, fontSize: 14, fontFace: FONT, bold: true, color: CYAN, margin: 0 });
  s.addText([
    { text: "绿线 HR-PV 随第一屏参数实时重算", options: { bullet: bu(), breakLine: true } },
    { text: "黑色虚线为政策基线（2100=2.2℃）", options: { bullet: bu(), breakLine: true } },
    { text: "对照 2℃ / 1.5℃ 温控目标线", options: { bullet: bu(), breakLine: true } },
    { text: "海洋选址降温效率显著高于陆地", options: { bullet: bu() } },
  ], { x: rx + 0.25, y: 2.55, w: rw - 0.4, h: 2.4, fontSize: 12, fontFace: FONT, color: TEXT, paraSpaceAfter: 9, margin: 0 });
  s.addShape(p.shapes.LINE, { x: rx + 0.25, y: 5.35, w: rw - 0.5, h: 0, line: { color: LINE, width: 0.75 } });
  s.addText("默认情景绿线 2100 落点 ≈1.71℃，满足 2℃ 目标", { x: rx + 0.25, y: 5.5, w: rw - 0.45, h: 1.2, fontSize: 12, fontFace: FONT, color: GREEN, lineSpacingMultiple: 1.3, margin: 0 });
})();

// ============ S14 规模对比 ============
(() => {
  const s = newSlide();
  pageTitle(s, "13 · SCALE", "实现 2℃ 目标所需部署规模对比");
  s.addChart(p.charts.BAR, [{
    name: "所需面积（万km²）",
    labels: ["沙漠·传统光伏", "沙漠·HR-PV", "海洋·传统光伏", "海洋·HR-PV"],
    values: [446, 187, 243, 137],
  }], {
    x: M, y: 1.9, w: 7.6, h: 4.6, barDir: "col",
    chartColors: [ORANGE, GREEN, ORANGE, GREEN],
    chartArea: { fill: { color: PANEL } }, plotArea: { fill: { color: PANEL } },
    catAxisLabelColor: TEXT, valAxisLabelColor: MUTED,
    catAxisLabelFontFace: FONT, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
    valGridLine: { color: LINE, size: 0.5 }, catGridLine: { style: "none" },
    showValue: true, dataLabelColor: TEXT, dataLabelFontSize: 13, dataLabelPosition: "outEnd",
    showLegend: false, valAxisMaxVal: 500,
    catAxisLineColor: LINE, valAxisLineColor: LINE,
  });
  card(s, M + 8.0, 1.9, W - 2 * M - 8.0, 2.2, HILITE);
  s.addText("−58%", { x: M + 8.3, y: 2.15, w: 4, h: 0.8, fontSize: 44, fontFace: "Arial", bold: true, color: GREEN, margin: 0 });
  s.addText("沙漠选址下 HR-PV 所需面积相对传统光伏的节省幅度（446→187 万km²）", { x: M + 8.3, y: 3.0, w: 4.1, h: 0.9, fontSize: 12.5, fontFace: FONT, color: TEXT, lineSpacingMultiple: 1.25, margin: 0 });
  card(s, M + 8.0, 4.35, W - 2 * M - 8.0, 2.15, PANEL);
  s.addText([
    { text: "50 年内部署 + 2070 净零 → 有望 1.5℃", options: { bullet: bu(), breakLine: true } },
    { text: "海洋下垫面 α0.081，单位面积降温效率更高", options: { bullet: bu(), breakLine: true } },
    { text: "参照：2050 全球净零需常规光伏约 70 万km²", options: { bullet: bu() } },
  ], { x: M + 8.3, y: 4.6, w: 4.1, h: 1.7, fontSize: 12, fontFace: FONT, color: TEXT, paraSpaceAfter: 8, margin: 0 });
  s.addText("来源：En-Cn 2026-7 研究方案；系统多情景模型（政策基线 2100=2.2℃）", { x: M, y: 6.75, w: 9, h: 0.3, fontSize: 10, fontFace: FONT, color: MUTED, margin: 0 });
})();

// ============ S15 经济性 ============
(() => {
  const s = newSlide();
  pageTitle(s, "14 · ECONOMICS", "经济可行性：唯一有直接收益的气候干预路径");
  const rows = [
    ["气候干预路径", "年投入（十亿美元）", "年直接收益", "生态风险"],
    ["碳减排", "3,200", "无", "无"],
    ["地表反照率", "8,000", "无", "中"],
    ["平流层气溶胶", "100", "无", "高"],
    ["HR-PV（本研究）", "4,000", "10,000–30,000", "低"],
  ];
  const tableRows = rows.map((r, i) => r.map((c, j) => ({
    text: c,
    options: {
      fontFace: j === 0 ? FONT : "Arial", fontSize: i === 0 ? 13 : 13.5,
      color: i === 0 ? CYAN : (i === 4 && (j === 2 || j === 3) ? GREEN : TEXT),
      bold: i === 0 || i === 4,
      fill: { color: i === 4 ? HILITE : (i === 0 ? PANEL2 : PANEL) },
      align: j === 0 ? "left" : "center", valign: "middle",
    },
  })));
  s.addTable(tableRows, { x: M, y: 2.0, w: 7.3, colW: [2.6, 1.9, 1.7, 1.1], border: { pt: 0.75, color: LINE }, rowH: 0.52, margin: 0.08 });
  const stats = [
    ["6.12%", "HR-PV 年化收益率", "vs 传统光伏 4.31%", GREEN],
    ["1 : 10", "建设碳排放减排比", "CO₂ 回收周期约 2.5 年", CYAN],
    ["6.14%", "所需年均面积增速", "全球产能可支撑", CYAN],
  ];
  stats.forEach((st, i) => {
    const y = 1.95 + i * 1.55;
    card(s, M + 7.7, y, W - 2 * M - 7.7, 1.38, i === 0 ? HILITE : PANEL);
    s.addText(st[0], { x: M + 7.95, y: y + 0.18, w: 2.2, h: 0.62, fontSize: 30, fontFace: "Arial", bold: true, color: st[3], margin: 0 });
    s.addText(st[1], { x: M + 10.3, y: y + 0.22, w: 2.2, h: 0.35, fontSize: 13, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
    s.addText(st[2], { x: M + 10.3, y: y + 0.6, w: 2.3, h: 0.55, fontSize: 11, fontFace: FONT, color: MUTED, margin: 0 });
  });
  s.addText("1km² 示范核算：总收入 = 能源 + 碳汇（80美元/吨） + 生态 + SRM 反射收入；来源：En-Cn 2026-7", { x: M, y: 6.75, w: 10, h: 0.3, fontSize: 10, fontFace: FONT, color: MUTED, margin: 0 });
})();

// ============ S16 AI + 结论 ============
(() => {
  const s = newSlide();
  pageTitle(s, "15 · AI & CONCLUSION", "智能分析与主要结论");
  shot(s, "aireport.png", M, 1.85, 6.6, 4.13);
  s.addText("DeepSeek 大模型自动生成七章节分析报告，数据与图表严格同源", { x: M, y: 6.1, w: 6.6, h: 0.3, fontSize: 11, fontFace: FONT, color: MUTED, margin: 0 });
  const cons = [
    "HR-PV 兼具碳减排与 SRM 双重效应，200万km² 级部署即可产生 −0.49℃ 的净降温",
    "实现 2℃ 目标所需面积为传统光伏的 42%（沙漠 187 vs 446 万km²）",
    "HR-PV 年化收益率 6.12%，是各气候干预路径中唯一具直接经济产出者",
    "系统实现参数-计算-情景-报告全链路联动，两屏数据严格一致",
  ];
  cons.forEach((c, i) => {
    const y = 1.9 + i * 1.18;
    s.addText(String(i + 1).padStart(2, "0"), { x: M + 7.0, y, w: 0.75, h: 0.5, fontSize: 22, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
    s.addText(c, { x: M + 7.8, y: y + 0.02, w: 4.85, h: 1.0, fontSize: 13.5, fontFace: FONT, color: TEXT, lineSpacingMultiple: 1.25, margin: 0 });
    if (i < 3) s.addShape(p.shapes.LINE, { x: M + 7.0, y: y + 1.0, w: 5.6, h: 0, line: { color: LINE, width: 0.5 } });
  });
})();

// ============ S17 展望 ============
(() => {
  const s = newSlide();
  s.addShape(p.shapes.OVAL, { x: -2.4, y: 3.8, w: 6.2, h: 6.2, fill: { color: PANEL }, line: { color: LINE, width: 1 } });
  s.addShape(p.shapes.OVAL, { x: 10.6, y: -2.6, w: 5.6, h: 5.6, fill: { color: PANEL2 }, line: { color: LINE, width: 1 } });
  s.addText("NEXT STEPS", { x: M, y: 1.0, w: 6, h: 0.4, fontSize: 14, fontFace: "Arial", color: CYAN, charSpacing: 5, margin: 0 });
  s.addText("研究展望", { x: M, y: 1.4, w: 8, h: 0.8, fontSize: 40, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
  const steps = [
    ["材料器件", "无稀有元素高反射镀膜，反射率 60%+、成本 <10 元/m²"],
    ["SRM 资产化", "反射碳当量核算标准（0.01α↑ = 0.007tCO₂/m²）与交易平台"],
    ["监测体系", "卫星星座遥感 + 地面站点 + 区块链存证"],
    ["示范验证", "图们 900m² 六方案对比实证"],
    ["国际合作", "标准规范、双边合作与联合国框架"],
  ];
  steps.forEach((st, i) => {
    const y = 2.55 + i * 0.86;
    s.addText(String(i + 1).padStart(2, "0"), { x: M, y, w: 0.75, h: 0.45, fontSize: 19, fontFace: "Arial", bold: true, color: CYAN, margin: 0 });
    s.addText(st[0], { x: M + 0.85, y: y + 0.02, w: 2.2, h: 0.4, fontSize: 16, fontFace: FONT, bold: true, color: TEXT, margin: 0 });
    s.addText(st[1], { x: M + 3.2, y: y + 0.06, w: 6.2, h: 0.6, fontSize: 12.5, fontFace: FONT, color: MUTED, margin: 0 });
  });
  s.addText("谢 谢", { x: 9.4, y: 6.2, w: 3.2, h: 0.7, fontSize: 30, fontFace: FONT, bold: true, color: CYAN, align: "right", margin: 0 });
})();

p.writeFile({ fileName: "D:/华能/高反射光伏与气候变化关联性预测研究_v2浅色版.pptx" }).then(() => console.log("PPT DONE"));
