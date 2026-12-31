/**
 * 多情景温升模型（En-Cn 2026）
 * 供"多情景温升对比图"与"AI分析报告"共用，保证图上曲线与报告分析数据完全一致
 */

export const YEAR_START = 2020
export const YEAR_END = 2100
export const S0 = 1361.0               // 太阳常数 W/m²
export const LAMBDA = 0.81             // 气候敏感度 K/(W/m²)（ECS 3.0K / 3.7W/m²）
export const C_CARBON = 1.4           // 碳减排降温系数 °C/单位效率@200万km²
export const A_REF_KM2 = 2e6           // 校准参考面积 200万km²
export const EARTH_AREA_KM2 = 5.1e8    // 地球表面积 km²
// SRM反射工程折减系数（乘法）：大面积铺设的污损、安装角度、板间隙使有效反射衰减。
// 乘法形式保留下垫面差异：同一面板在陆地（Δα小）与海洋（Δα大）的降温仍然不同
export const SRM_DERATE = 0.55

// 碳中和路径：2070年全球净零后温度变化不再继续上升，基线在2070年值处走平
export const CARBON_NEUTRAL_YEAR = 2070
export function carbonNeutralTemp(t) {
  return t <= CARBON_NEUTRAL_YEAR ? baselineTemp(t) : baselineTemp(CARBON_NEUTRAL_YEAR)
}

// 固定参照材料
export const REF_TRADITIONAL = { albedo: 0.16, efficiency: 0.23, name: '传统光伏' }
export const REF_MIRROR = { albedo: 0.95, efficiency: 0.00, name: '镜面材料' }

// 政策基线：2020=+1.2℃ → 2100=+2.2℃，微凹上扬（双锚点插值）
export function baselineTemp(t) {
  const x = (t - YEAR_START) / (YEAR_END - YEAR_START)
  return 1.2 + 1.0 * (1 - Math.pow(1 - x, 1.8))
}

/**
 * 计算某材料在某情景下的温升轨迹
 * @param {Object} material - { albedo, efficiency }
 * @param {Object} surface - { albedo, irradiance } 下垫面参数
 * @param {number} areaWan - 铺设面积（万km²）
 * @param {number} scheduleYears - 建设工期（年）
 * @returns {{years: number[], temps: number[]}}
 */
export function scenarioCurve(material, surface, areaWan, scheduleYears, { carbonNeutral = false } = {}) {
  const years = []
  const temps = []
  const baseFn = carbonNeutral ? carbonNeutralTemp : baselineTemp
  // 碳减排按累计发电量计（早建成=更多累计绿电与累计避免排放），
  // 以 80年工期@2100 的累计装机·年（A_REF×40）为归一基准，与第一屏满铺口径一致
  let cumPanelYears = 0
  const CUM_NORM = A_REF_KM2 * 40 // 80年线性工期至2100的∫A dt（=0.5×80×A_REF）

  for (let t = YEAR_START; t <= YEAR_END; t++) {
    // 线性爬坡：50年工期建100km²即每年2km²，面积逐年累积
    const frac = Math.min(Math.max((t - YEAR_START) / scheduleYears, 0), 1)
    const areaKm2 = areaWan * 1e4 * frac
    cumPanelYears += areaKm2

    // SRM反射降温：λ × S0/4 × Δα × 覆盖率 × 工程折减（瞬时效应，仅计高于下垫面部分）
    const dAlpha = Math.max(0, material.albedo - surface.albedo)
    const coverage = areaKm2 / EARTH_AREA_KM2
    const srmCooling = LAMBDA * (S0 / 4) * dAlpha * coverage * SRM_DERATE

    // 碳减排降温：与效率、累计发电量（相对80年工期基准）、辐照度成正比
    const carbonCooling = C_CARBON * material.efficiency
      * Math.min(cumPanelYears / CUM_NORM, 1.3)
      * (surface.irradiance / 1650)

    years.push(t)
    temps.push(Number((baseFn(t) - srmCooling - carbonCooling).toFixed(3)))
  }
  return { years, temps }
}

/**
 * 生成四子图情景摘要（供AI分析报告使用）
 * @param {Object} material - 绿色HR-PV材料 { albedo, efficiency }
 * @param {number} albedoLand - 陆地反照率（第一屏输入）
 * @param {number} areaWan - 铺设面积（万km²）
 */
// 情景图共享配置（图表组件写入，AI报告摘要读取）
export const scenarioConfig = { scheduleYears: 80 }

export function scenarioSummary(material, albedoLand, areaWan, scheduleYears = scenarioConfig.scheduleYears) {
  const landSurface = { albedo: albedoLand, irradiance: 1650 }
  const oceanSurface = { albedo: 0.081, irradiance: 1250 }
  // 四子图 = 政策情景（当前政策 / 2070碳中和）× 下垫面（陆地 / 海洋），工期为输入参数
  const subplots = [
    { id: 'a', name: `陆地·当前政策·${scheduleYears}年工期` },
    { id: 'b', name: `海洋·当前政策·${scheduleYears}年工期` },
    { id: 'c', name: `陆地·2070碳中和·${scheduleYears}年工期` },
    { id: 'd', name: `海洋·2070碳中和·${scheduleYears}年工期` }
  ]

  return subplots.map(sp => {
    const surface = sp.name.startsWith('陆地') ? landSurface : oceanSurface
    const carbonNeutral = sp.name.includes('碳中和')
    const opts = carbonNeutral ? { carbonNeutral: true } : {}
    const curves = {
      '基线2100(℃)': Number(((carbonNeutral ? carbonNeutralTemp(YEAR_END) : baselineTemp(YEAR_END)).toFixed(3))),
      '传统光伏(α0.16)': REF_TRADITIONAL,
      [`HR-PV(α${material.albedo})`]: material,
      '镜面(α0.95)': REF_MIRROR
    }
    const result = { 场景: sp.name, 下垫面反照率: surface.albedo }
    let greenTemps = null
    for (const [label, mat] of Object.entries(curves)) {
      if (typeof mat === 'number') {
        result[label] = mat
        continue
      }
      const c = scenarioCurve(mat, surface, areaWan, scheduleYears, opts)
      const v2100 = c.temps[c.temps.length - 1]
      result[label] = v2100
      if (mat === material) greenTemps = c.temps
    }
    // HR-PV曲线的达标情况
    const green2100 = greenTemps[greenTemps.length - 1]
    result['HR-PV达标'] = green2100 < 2.0 ? (green2100 < 1.5 ? '优于1.5℃目标' : '满足2℃目标') : '未达2℃目标'
    return result
  })
}
