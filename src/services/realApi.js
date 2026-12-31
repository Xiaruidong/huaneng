/**
 * 真实物理计算API服务
 * 连接后端EBM模型计算服务
 */

// API 地址可配：.env 中设置 VITE_EBM_API（生产如 https://api.example.com），
// 未配置时默认本机开发地址
const API_BASE_URL = (import.meta.env.VITE_EBM_API || 'http://localhost:8001').replace(/\/$/, '')

// 获取物理常数
export async function getPhysicalConstants() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/constants`)
    if (!response.ok) throw new Error('获取物理常数失败')
    return await response.json()
  } catch (error) {
    console.error('获取物理常数错误:', error)
    return null
  }
}

// 获取真实场景配置
export async function getRealScenarios() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/scenarios`)
    if (!response.ok) throw new Error('获取场景配置失败')
    return await response.json()
  } catch (error) {
    console.error('获取场景配置错误:', error)
    return null
  }
}

// 验证模拟参数
export async function validateSimulationParams(params) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/validate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(params)
    })
    if (!response.ok) throw new Error('参数验证失败')
    return await response.json()
  } catch (error) {
    console.error('参数验证错误:', error)
    return null
  }
}

// 运行真实模拟计算（提交任务）
export async function runRealSimulation(params) {
  const response = await fetch(`${API_BASE_URL}/api/simulate/real`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(params),
    signal: AbortSignal.timeout(3000) // 后端不在线时快速失败，回退本地模型
  })
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail?.error || error.detail || '模拟计算请求失败')
  }
  return await response.json()
}

// 获取计算结果（202=计算中，已完成返回完整结果）
async function fetchTaskResult(taskId) {
  const response = await fetch(`${API_BASE_URL}/api/simulate/real/${taskId}`, { signal: AbortSignal.timeout(3000) })
  if (response.status === 202) return null // 仍在计算
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail?.task_error || error.detail || '获取结果失败')
  }
  return await response.json()
}

/**
 * 提交EBM精确计算并等待结果
 * @param {Object} params - 模拟参数
 * @param {Object} options - { timeoutMs: 总超时(默认10秒) }
 * @returns {Promise<Object>} 与quickCalculate同构的结果（success/data）
 */
export async function runEbmSimulation(params, { timeoutMs = 10000 } = {}) {
  const submitResult = await runRealSimulation(params)
  const taskId = submitResult?.task_id
  if (!taskId) throw new Error('计算服务未返回任务ID')

  const deadline = Date.now() + timeoutMs
  const pollInterval = 200

  while (Date.now() < deadline) {
    const result = await fetchTaskResult(taskId)
    if (result) {
      if (result.success) return result
      throw new Error(result.error || 'EBM计算失败')
    }
    await new Promise(resolve => setTimeout(resolve, pollInterval))
  }
  throw new Error(`计算超时(${timeoutMs}ms)`)
}

// 获取计算结果
export async function getSimulationResult(taskId) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/simulate/real/${taskId}`)
    if (!response.ok) throw new Error('获取结果失败')
    return await response.json()
  } catch (error) {
    console.error('获取结果错误:', error)
    return null
  }
}

// 轮询任务状态
export async function pollTaskStatus(taskId, onUpdate, onComplete, onError) {
  const pollInterval = 1000 // 1秒
  const maxAttempts = 300 // 最多5分钟

  let attempts = 0

  const poll = async () => {
    attempts++

    try {
      const result = await getSimulationResult(taskId)

      if (!result) {
        if (onError) onError('获取结果失败')
        return
      }

      if (onUpdate) onUpdate(result)

      // 检查任务状态
      if (result.status === 'completed') {
        if (onComplete) onComplete(result.data)
        return
      } else if (result.status === 'failed') {
        if (onError) onError(result.error || '计算失败')
        return
      } else if (attempts >= maxAttempts) {
        if (onError) onError('计算超时')
        return
      } else {
        // 继续轮询
        setTimeout(poll, pollInterval)
      }
    } catch (error) {
      if (onError) onError(error.message)
    }
  }

  poll()
}

// 与文献数据对比
export async function compareWithLiterature() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/compare/with-literature`)
    if (!response.ok) throw new Error('获取文献数据失败')
    return await response.json()
  } catch (error) {
    console.error('获取文献数据错误:', error)
    return null
  }
}

// 快速计算（简化版，用于实时更新）
// 光伏效应部分（SRM反射+碳减排）与第二屏"多情景温升对比"采用完全相同的公式与系数，
// 保证两屏结果对应：第一屏ΔT = 第二屏绿线满铺后的降温量（陆地子图口径）
export function quickCalculate(params) {
  // 基于真实常数的简化计算
  const S0 = 1361.0 // 太阳常数 W/m²
  const LAMBDA = 0.81 // 气候敏感度 K/(W/m²)，与多情景模型一致
  const C_CARBON = 1.4  // 碳减排降温系数 °C/单位效率@200万km²（与多情景模型同源校准）
  const SRM_DERATE = 0.55 // SRM反射工程折减系数（与多情景模型一致）
  const A_REF_RATIO = 0.00392 // 200万km²对应的地球表面积覆盖率

  const albedo_land = params.albedo_land ?? 0.35
  const albedo_ocean = params.albedo_ocean ?? 0.06
  const albedo_pv = params.albedo_pv ?? 0.6
  const coverage_ratio = params.coverage_ratio ?? 0.00392
  const pv_efficiency = params.pv_efficiency ?? 0.2
  const co2_current = params.co2_current ?? 420.0

  // 基准行星反照率（Hyde公式，全球海陆混合）
  const land_fraction = 0.29
  const surface_albedo = land_fraction * albedo_land + (1 - land_fraction) * albedo_ocean
  const base_planetary_albedo = 0.248 + 0.425 * surface_albedo

  // 基准平衡温度（能量平衡方程）
  const AREF = 210.2
  const B = 2.15
  const base_flux_in = 0.25 * (1 - base_planetary_albedo) * S0
  const co2_forcing = 5.35 * Math.log(co2_current / 280.0)
  const base_temp = (base_flux_in + co2_forcing - AREF) / B

  // SRM反射降温：λ × S0/4 × Δα × 覆盖率（陆地上铺设，仅计反照率高于下垫面的部分）
  const dAlpha = Math.max(0, albedo_pv - albedo_land)
  const srmCooling = LAMBDA * (S0 / 4) * dAlpha * coverage_ratio * SRM_DERATE

  // 碳减排降温：与效率、铺设规模（相对200万km²校准点）成正比
  const carbonCooling = C_CARBON * pv_efficiency * Math.min(coverage_ratio / A_REF_RATIO, 1.3)

  const temp_change = -(srmCooling + carbonCooling)
  const pv_temp = base_temp + temp_change

  // 年发电量：铺设面积 × 辐照度(1650kWh/m²/yr) × 效率 × 系统综合效率(0.8×0.8×0.96)
  const areaKm2 = coverage_ratio * 5.1e8
  const annualGenerationKWh = areaKm2 * 1e6 * 1650 * pv_efficiency * 0.6144

  // CO2减排量（等效ppm，由碳减排降温反解辐射强迫得到，与多情景模型一致）
  const co2_reduction_ppm = Math.max(0,
    co2_current * (1 - Math.exp(-carbonCooling / (LAMBDA * 5.35))))

  // 光伏情景行星反照率（显示用）
  const pv_planetary_albedo = base_planetary_albedo + dAlpha * coverage_ratio

  return {
    success: true,
    data: {
      baseline: {
        equilibrium_temp: base_temp,
        planetary_albedo: base_planetary_albedo
      },
      pv_scenario: {
        equilibrium_temp: pv_temp,
        planetary_albedo: pv_planetary_albedo,
        co2_reduction: co2_reduction_ppm,
        final_co2_concentration: co2_current - co2_reduction_ppm,
        annual_generation_kwh: annualGenerationKWh
      },
      comparison: {
        temperature_change: temp_change,
        albedo_change: dAlpha * coverage_ratio,
        cooling_effect: temp_change < 0,
        // 等效辐射强迫：ΔT/λ，模型一手量（IPCC气候干预评估的标准单位）
        radiative_forcing: temp_change / LAMBDA,
        // 外逸长波辐射变化：由模型自身线性参数化 OLR=210.2+2.15T 推出
        olr_change: B * temp_change,
        // 以下两个为旧版经验指标，仅为兼容历史记录/数据库保留，界面不再展示
        heat_island_effect: temp_change * 1.1,
        cooling_efficiency: Math.abs(temp_change) * 10
      }
    }
  }
}

// 默认参数
export const defaultParams = {
  latitude: 38.5,
  longitude: 105.0,
  albedo_pv: 0.6,
  coverage_ratio: 0.00392,     // 200万km²（En-Cn 2026 基准情景）
  pv_efficiency: 0.2,
  albedo_land: 0.3,
  albedo_ocean: 0.06,
  co2_current: 420.0,
  initial_temp: 15.0,
  simulation_years: 100,
  time_step: 1.0
}

// 场景预设
export const scenarioPresets = {
  northwest_china: {
    name: '中国西北地区',
    description: '西北沙漠地区，太阳能资源丰富',
    params: {
      ...defaultParams,
      latitude: 38.5,
      longitude: 105.0,
      albedo_pv: 0.438,
      coverage_ratio: 0.00392, // 200万km²
      albedo_land: 0.35,
      initial_temp: 15.0
    }
  },
  qinghai_tibet: {
    name: '青藏高原地区',
    description: '高海拔地区，辐射强度大',
    params: {
      ...defaultParams,
      latitude: 32.5,
      longitude: 95.0,
      albedo_pv: 0.28,
      coverage_ratio: 0.00196, // 100万km²
      pv_efficiency: 0.24,
      albedo_land: 0.28,
      initial_temp: 12.0
    }
  },
  coastal_area: {
    name: '沿海发达地区',
    description: '东部沿海，经济发达',
    params: {
      ...defaultParams,
      latitude: 31.0,
      longitude: 121.0,
      albedo_pv: 0.25,
      coverage_ratio: 0.00392, // 200万km²
      pv_efficiency: 0.22,
      albedo_land: 0.20,
      initial_temp: 18.0
    }
  }
}
