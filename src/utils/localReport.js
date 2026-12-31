/**
 * 本地标准化分析报告模板（无 API Key / 大模型不可用时的兜底）
 * 报告结构与 DeepSeek 在线版保持一致（七章节），数值由当前计算结果与
 * 多情景模型实时填充，不依赖任何外部服务。
 */
import { scenarioSummary, scenarioConfig, EARTH_AREA_KM2 } from './scenarioModel.js'

const f4 = (v) => (typeof v === 'number' && isFinite(v) ? v.toFixed(4) : '---')
const f1 = (v) => (typeof v === 'number' && isFinite(v) ? v.toFixed(1) : '---')

/**
 * 生成本地模板报告
 * @param {Object} params - 模拟参数（simulationState.params）
 * @param {Object} results - 计算结果（simulationState.results）
 * @returns {string} Markdown 文本
 */
export function buildLocalReport(params, results) {
  const cmp = results?.comparison || {}
  const pv = results?.pv_scenario || {}
  const base = results?.baseline || {}
  const areaWan = Math.round((params.coverage_ratio ?? 0.00392) * (EARTH_AREA_KM2 / 1e4))
  const sched = scenarioConfig.scheduleYears

  // 多情景数据（与四子图同源）
  const subplots = scenarioSummary(
    { albedo: params.albedo_pv, efficiency: params.pv_efficiency },
    params.albedo_land ?? 0.35,
    areaWan
  )
  const [aPolicyLand, aPolicyOcean, cnLand, cnOcean] = subplots
  const greenKey = (sp) => Object.keys(sp).find(k => k.startsWith('HR-PV'))
  const gVal = (sp) => f4(sp[greenKey(sp)])
  const dT = cmp.temperature_change ?? 0
  const isCooling = cmp.cooling_effect ?? dT < 0
  const dF = cmp.radiative_forcing ?? (dT / 0.81)
  const olr = cmp.olr_change ?? (2.15 * dT)
  const co2Red = pv.co2_reduction ?? 0
  const gen = (pv.annual_generation_kwh || 0) / 1e12
  const albedoChange = cmp.albedo_change ?? 0

  return `# 光伏部署气候效应分析报告（标准化）

## 摘要

本报告基于零维能量平衡模型（GEBM，解析平衡解）生成。模拟设定：高反射光伏组件反照率 ${params.albedo_pv}、转化效率 ${(params.pv_efficiency * 100).toFixed(0)}%、覆盖面积 ${areaWan} 万km²、陆地下垫面反照率 ${params.albedo_land}、CO₂ 初始浓度 ${params.co2_current} ppm。计算结果显示：光伏情景平衡温度较基准变化 ${f4(dT)} ℃，等效辐射强迫 ${f4(dF)} W/m²，CO₂ 减排 ${co2Red.toFixed(2)} ppm，年发电量约 ${f1(gen)} 万亿kWh。综合判定：${isCooling ? '降温效应成立，光伏工程在该规模下为净降温源' : '表现为净升温效应，建议提升组件反照率或调整部署规模'}。

## 1 能量平衡与辐射收支分析

基准情景行星反照率为 ${f4(base.planetary_albedo)}，对应平衡温度 ${f4(base.equilibrium_temp)} ℃（初始温度 ${params.initial_temp} ℃）。光伏部署后行星反照率变化 ${f4(albedoChange)}，外逸长波辐射变化 ${f4(olr)} W/m²（按线性参数化 OLR = 210.2 + 2.15T 推出）。能量平衡由太阳短波收支、CO₂ 辐射强迫（5.35·ln(C/C₀)）与长波外逸三项构成，系统弛豫时间约 3.1 年，约 10 年达到平衡。

## 2 光伏部署的反照率效应（SRM）

组件反照率 ${params.albedo_pv} ${params.albedo_pv > (params.albedo_land ?? 0.35) ? '高于' : '不高于'}陆地下垫面反照率 ${params.albedo_land}，反射降温通道${params.albedo_pv > (params.albedo_land ?? 0.35) ? '生效' : '未开启（传统组件情形）'}。按 λ=0.81 K/(W/m²) 的气候敏感度与 0.55 的工程折减系数，反射通道贡献随覆盖面积线性增长，不受碳减排上限约束。

## 3 温度变化与气候效应

平衡温度变化 ΔT = ${f4(dT)} ℃（${isCooling ? '降温' : '升温'}），等效辐射强迫 ΔF = ΔT/λ = ${f4(dF)} W/m²。多情景温升对比（建设工期 ${sched} 年）：当前政策路径下绿线 2100 年落点——陆地 ${gVal(aPolicyLand)} ℃、海洋 ${gVal(aPolicyOcean)} ℃；2070 碳中和情景下——陆地 ${gVal(cnLand)} ℃、海洋 ${gVal(cnOcean)} ℃。达标情况：${[aPolicyLand, aPolicyOcean].map(sp => `${sp['场景'].split('·')[0]}：${sp['HR-PV达标']}`).join('；')}。

## 4 CO₂ 减排效应

年发电量约 ${f1(gen)} 万亿kWh，折算 CO₂ 减排 ${co2Red.toFixed(2)} ppm（终态浓度 ${f1(pv.final_co2_concentration)} ppm）。碳减排降温随累计发电量增长并在覆盖约 260 万km² 后趋于饱和；当前规模处于${areaWan <= 260 ? '线性增长' : '饱和'}区间。

## 5 多情景温升对比分析

四子图 = 政策情景（当前政策 / 2070碳中和）× 下垫面（陆地 / 海洋）。绿线（HR-PV）随参数实时重算；黑色基线为当前政策路径（2100 年 2.2℃），碳中和情景基线于 2070 年走平。各情景 2100 年落点：${subplots.map(sp => `${sp['场景']} ${gVal(sp)}℃`).join('；')}。海洋下垫面反照率低（0.081），同等面积降温效率高于陆地。

## 6 综合评估与结论

（1）该部署规模下 ΔT = ${f4(dT)} ℃，${isCooling ? '光伏工程由增温源转变为降温源' : '仍表现为增温，需调整材料或规模'}；（2）反射与碳减排双通道${params.albedo_pv >= 0.6 ? '协同工作，综合降温优于传统方案' : '中反射通道贡献有限'}；（3）碳中和情景下绿线 2100 年落点较当前政策路径低约 ${f4(gVal(aPolicyLand) - gVal(cnLand))} ℃，凸显能源转型与 SRM 协同的价值。

## 7 模型局限性与进一步建议

本报告基于零维全球平均模型，未分辨纬度与区域差异；碳减排系数经原型情景校准，绝对数值存在不确定性；局地热环境效应需四分量能量平衡模型补充评估。建议：（1）结合二维 EBM 或地球系统模式复核区域响应；（2）以示范项目实测校准反射碳当量系数；（3）在碳价与镀膜成本不确定区间内开展成本-效益敏感性分析。

---
*本报告由系统本地模板自动生成（未调用大模型），数据与界面计算结果严格同源。*`
}
