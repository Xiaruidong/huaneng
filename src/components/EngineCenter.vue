<template>
  <div class="engine-center">
    <!-- 顶部横幅 -->
    <div class="engine-banner">
      <div class="banner-side left">
        <div class="side-row"><span class="side-label">模型</span><span class="side-value">{{ modelLabel }}</span></div>
        <div class="side-row"><span class="side-label">常数来源</span><span class="side-value">CODATA 2018 · IPCC AR5</span></div>
        <div class="side-row"><span class="side-label">积分方法</span><span class="side-value">{{ integrationMethod }}</span></div>
      </div>

      <div class="banner-title">
        <div class="banner-corner tl"></div>
        <div class="banner-corner tr"></div>
        <div class="banner-corner bl"></div>
        <div class="banner-corner br"></div>
        <div class="banner-main">光伏热效应模拟系统 — 计算引擎中心</div>
        <div class="banner-sub">Real_EBM v2.0 · 零维能量平衡模型 · 数值积分求解</div>
      </div>

      <div class="banner-side right">
        <canvas ref="sparkCanvas" class="banner-spark"></canvas>
        <div class="side-row"><span class="side-label">计算来源</span><span class="side-value">{{ sourceLabel }}</span></div>
        <div class="side-row"><span class="side-label">状态</span><span :class="['side-value', isCalculating ? 'blink' : '']">{{ isCalculating ? '计算中' : (results ? '已完成' : '待命') }}</span></div>
      </div>
    </div>

    <!-- 计算流水线 -->
    <div class="pipeline">
      <template v-for="(stage, i) in stages" :key="stage.key">
        <div :class="['stage-card', stageState(i)]">
          <div class="stage-head">
            <span class="stage-index">STEP {{ String(i + 1).padStart(2, '0') }}</span>
            <span :class="['stage-status', stageState(i)]">{{ stageStatusText(i) }}</span>
          </div>
          <div class="stage-icon">
            <svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round" v-html="iconSvg(stage.key)"></svg>
          </div>
          <div class="stage-title">{{ stage.title }}</div>
          <div class="stage-desc">{{ stage.desc }}</div>
          <canvas :ref="el => setCanvasRef(i, el)" class="stage-chart"></canvas>
          <div class="stage-kpis">
            <div v-for="kpi in stageKpis[i]" :key="kpi.label" class="kpi">
              <span class="kpi-label">{{ kpi.label }}</span>
              <span :class="['kpi-value', kpi.tone]">{{ kpi.value }}</span>
            </div>
          </div>
        </div>

        <div v-if="i < stages.length - 1" :class="['pipeline-arrow', { active: arrowActive(i) }]">
          <svg viewBox="0 0 24 24" width="22" height="22">
            <path d="M4 4 L18 12 L4 20 Z" fill="currentColor" />
          </svg>
        </div>
      </template>
    </div>

    <!-- 底部信息条 -->
    <div class="engine-footer">
      <div class="footer-item">
        <span class="footer-label">基准平衡温度</span>
        <span class="footer-value">{{ fmt(results?.baseline?.equilibrium_temp) }} °C</span>
      </div>
      <div class="footer-item">
        <span class="footer-label">光伏情景平衡温度</span>
        <span class="footer-value">{{ fmt(results?.pv_scenario?.equilibrium_temp) }} °C</span>
      </div>
      <div class="footer-item">
        <span class="footer-label">平衡时间</span>
        <span class="footer-value">{{ equilibriumTimeLabel }}</span>
      </div>
      <div class="footer-item">
        <span class="footer-label">收敛状态</span>
        <span :class="['footer-value', convergenceTone]">{{ convergenceLabel }}</span>
      </div>
      <div class="footer-item">
        <span class="footer-label">综合结论</span>
        <span :class="['footer-value', results?.comparison?.cooling_effect ? 'tone-cool' : 'tone-warm']">
          {{ conclusionLabel }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useSimulation } from '@/composables/useSimulation'

const { simulationState } = useSimulation()
const results = computed(() => simulationState.results)
const params = computed(() => simulationState.params)
const isCalculating = computed(() => simulationState.isCalculating)

// 模型常数（与后端 RealEBMModel / 前端 quickCalculate 一致）
const S0 = 1361.0
const A_REF = 210.2
const B_LIN = 2.15
const C0 = 280.0

// ============== 阶段定义 ==============
const stages = [
  { key: 'energy', title: '能量平衡计算', desc: '净辐射收支与辐射强迫解析' },
  { key: 'optics', title: '光学特性计算', desc: '行星反照率推算与光伏修正' },
  { key: 'thermal', title: '温升计算', desc: '能量平衡方程数值积分求解' },
  { key: 'carbon', title: '减排计算', desc: '发电量折算与CO₂减排评估' },
  { key: 'summary', title: '综合评估', desc: '局部与全球效应整合输出' }
]

// 简洁线条风SVG图标（stroke描边，currentColor随状态着色）
const STAGE_ICONS = {
  energy: '<path d="M13 2 L5 13 H11 L10 22 L19 10 H13 Z"/>',
  optics: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1"/>',
  thermal: '<path d="M10 4a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0z"/><path d="M12 9v5"/>',
  carbon: '<path d="M4 20C4 10 10 4 20 4c0 10-6 16-16 16z"/><path d="M4 20C8 14 12 10 16 8"/>',
  summary: '<path d="M5 20h14"/><path d="M7 16v-4M12 16V9M17 16v-6"/>'
}
const iconSvg = (key) => STAGE_ICONS[key] || ''

// ============== 中间量（各阶段共享） ==============
const derived = computed(() => {
  const r = results.value
  const p = params.value
  if (!r) return null
  const aBase = r.baseline?.planetary_albedo ?? 0.3
  const aPv = r.pv_scenario?.planetary_albedo ?? aBase
  const tBase = r.baseline?.equilibrium_temp ?? 15
  const tPv = r.pv_scenario?.equilibrium_temp ?? tBase
  return {
    absorbedBase: 0.25 * (1 - aBase) * S0,
    absorbedPv: 0.25 * (1 - aPv) * S0,
    co2Forcing: 5.35 * Math.log(Math.max(p.co2_current ?? 420, C0) / C0),
    outgoingBase: A_REF + B_LIN * tBase,
    outgoingPv: A_REF + B_LIN * tPv,
    albedoBase: aBase,
    albedoPv: aPv,
    co2Current: p.co2_current ?? 420,
    co2After: r.pv_scenario?.final_co2_concentration ?? p.co2_current ?? 420
  }
})

// ============== KPI ==============
const fmt = (v, digits = 4) => (typeof v === 'number' && isFinite(v) ? v.toFixed(digits) : '---')

const stageKpis = computed(() => {
  const d = derived.value
  const r = results.value
  if (!d || !r) {
    return stages.map(() => [
      { label: '等待计算', value: '---' },
      { label: '等待计算', value: '---' }
    ])
  }
  const cmp = r.comparison || {}
  return [
    // 能量平衡
    [
      { label: '吸收辐射(基准)', value: `${fmt(d.absorbedBase, 2)} W/m²` },
      { label: '吸收辐射(光伏)', value: `${fmt(d.absorbedPv, 2)} W/m²` },
      { label: 'CO₂辐射强迫', value: `${fmt(d.co2Forcing, 2)} W/m²` }
    ],
    // 光学特性
    [
      { label: '行星反照率(基准)', value: fmt(d.albedoBase) },
      { label: '行星反照率(光伏)', value: fmt(d.albedoPv) },
      { label: '反照率变化 Δα', value: fmt(cmp.albedo_change), tone: (cmp.albedo_change || 0) > 0 ? 'tone-cool' : 'tone-warm' }
    ],
    // 温升
    [
      { label: '平衡温度(基准)', value: `${fmt(r.baseline?.equilibrium_temp)} °C` },
      { label: '平衡温度(光伏)', value: `${fmt(r.pv_scenario?.equilibrium_temp)} °C` },
      { label: '温度变化 ΔT', value: `${fmt(cmp.temperature_change)} °C`, tone: cmp.cooling_effect ? 'tone-cool' : 'tone-warm' }
    ],
    // 减排
    [
      { label: 'CO₂减排量', value: `${fmt(r.pv_scenario?.co2_reduction)} ppm` },
      { label: '终态CO₂浓度', value: `${fmt(d.co2After, 1)} ppm` },
      { label: '减排贡献', value: r.pv_scenario?.co2_reduction > 0 ? '生效' : '可忽略' }
    ],
    // 综合评估
    [
      { label: '净温度效应', value: `${fmt(cmp.temperature_change)} °C`, tone: cmp.cooling_effect ? 'tone-cool' : 'tone-warm' },
      { label: '等效辐射强迫', value: `${fmt(cmp.radiative_forcing ?? r?.comparison?.temperature_change / 0.81)} W/m²` },
      { label: '评估结论', value: cmp.cooling_effect ? '降温效应' : '升温效应', tone: cmp.cooling_effect ? 'tone-cool' : 'tone-warm' }
    ]
  ]
})

// ============== 状态机（计算时逐级点亮） ==============
const activeStage = ref(-1) // -1: 无任务, 5: 全部完成
let stageTimer = null

watch(isCalculating, (calculating) => {
  if (calculating) {
    activeStage.value = 0
    stageTimer = setInterval(() => {
      activeStage.value = Math.min(activeStage.value + 1, stages.length - 1)
    }, 350)
  } else {
    clearInterval(stageTimer)
    stageTimer = null
    activeStage.value = results.value ? stages.length : -1
  }
}, { immediate: true })

onBeforeUnmount(() => clearInterval(stageTimer))

const stageState = (i) => {
  if (activeStage.value >= stages.length) return 'complete'
  if (activeStage.value === i) return 'running'
  return 'idle'
}
const stageStatusText = (i) => {
  const s = stageState(i)
  return s === 'complete' ? '✓ 完成' : s === 'running' ? '计算中' : '待命'
}
const arrowActive = (i) => activeStage.value > i || activeStage.value >= stages.length

// ============== 标签 ==============
const modelLabel = computed(() =>
  simulationState.calculationSource === 'ebm' ? 'Real_EBM v2.0（数值积分）' : 'EBM 解析平衡模型'
)
const sourceLabel = computed(() => {
  const s = simulationState.calculationSource
  return s === 'ebm' ? 'EBM 计算服务' : s ? '内置解析求解' : '未计算'
})
const integrationMethod = computed(() =>
  simulationState.calculationSource === 'ebm' ? 'Euler（1年步长）' : '解析平衡解'
)
const convergenceTone = computed(() => {
  const c = results.value?.baseline?.convergence
  return c?.converged ? 'tone-cool' : ''
})
const equilibriumTimeLabel = computed(() => {
  const t = results.value?.baseline?.equilibrium_time
  if (typeof t === 'number') return `${t} 年`
  return results.value ? '解析解（瞬时）' : '---'
})
const convergenceLabel = computed(() => {
  const c = results.value?.baseline?.convergence
  if (c) return c.converged ? `已收敛 (${fmt(c.rate, 2)})` : '未收敛'
  return results.value ? '解析平衡解' : '---'
})
const conclusionLabel = computed(() => {
  const cmp = results.value?.comparison
  if (!cmp) return '---'
  return cmp.cooling_effect ? '光伏部署产生净降温效应' : '光伏部署产生净升温效应'
})

// ============== 迷你图表（Canvas 手绘） ==============
const sparkCanvas = ref(null)
const stageCanvases = []

const setCanvasRef = (i, el) => {
  if (el) stageCanvases[i] = el
}

const textColor = (canvas) => getComputedStyle(canvas).color || '#6a78a0'

const setupCanvas = (canvas) => {
  const dpr = window.devicePixelRatio || 1
  const w = canvas.clientWidth || 160
  const h = canvas.clientHeight || 70
  canvas.width = w * dpr
  canvas.height = h * dpr
  const ctx = canvas.getContext('2d')
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, w, h)
  return { ctx, w, h }
}

const drawBars = (canvas, items, unit = '') => {
  const { ctx, w, h } = setupCanvas(canvas)
  if (!items.length) return
  const pad = 6
  const labelH = 10
  const valueH = 10
  const barW = (w - pad * 2) / items.length
  const maxV = Math.max(...items.map(it => Math.abs(it.v)), 1e-9)
  const axisY = h - labelH
  ctx.font = '8px sans-serif'
  ctx.textAlign = 'center'
  items.forEach((it, i) => {
    const bh = (Math.abs(it.v) / maxV) * (axisY - valueH - 4)
    const x = pad + i * barW + barW * 0.2
    const bw = barW * 0.6
    ctx.fillStyle = it.color
    ctx.globalAlpha = 0.85
    ctx.fillRect(x, axisY - bh, bw, bh)
    ctx.globalAlpha = 1
    ctx.fillStyle = textColor(canvas)
    ctx.fillText(it.label, x + bw / 2, h - 1)
    ctx.fillStyle = it.color
    ctx.fillText(it.v.toFixed(1) + unit, x + bw / 2, axisY - bh - 2)
  })
}

const drawHBars = (canvas, items) => {
  const { ctx, w, h } = setupCanvas(canvas)
  if (!items.length) return
  const rowH = h / items.length
  const maxV = Math.max(...items.map(it => Math.abs(it.v)), 1e-9)
  ctx.font = '9px sans-serif'
  items.forEach((it, i) => {
    const y = i * rowH + rowH * 0.3
    ctx.fillStyle = textColor(canvas)
    ctx.textAlign = 'left'
    ctx.font = '9px sans-serif'
    ctx.fillText(it.label, 2, y + 8)
    const labelW = 62
    const barMax = w - labelW - 40
    ctx.fillStyle = it.color
    ctx.globalAlpha = 0.85
    ctx.fillRect(labelW, y, (Math.abs(it.v) / maxV) * barMax, rowH * 0.45)
    ctx.globalAlpha = 1
    ctx.fillStyle = textColor(canvas)
    ctx.fillText(it.v.toFixed(4), labelW + (Math.abs(it.v) / maxV) * barMax + 4, y + 8)
  })
}

const drawLines = (canvas, seriesArr) => {
  const { ctx, w, h } = setupCanvas(canvas)
  const all = seriesArr.flatMap(s => s.data)
  if (!all.length) return
  const min = Math.min(...all)
  const max = Math.max(...all)
  const span = (max - min) || 1
  const padX = 4, padY = 8
  // 零线/网格
  ctx.strokeStyle = 'rgba(106,120,160,0.25)'
  ctx.setLineDash([3, 3])
  ctx.beginPath()
  ctx.moveTo(padX, h / 2)
  ctx.lineTo(w - padX, h / 2)
  ctx.stroke()
  ctx.setLineDash([])
  seriesArr.forEach(s => {
    const n = s.data.length
    ctx.strokeStyle = s.color
    ctx.lineWidth = 1.5
    ctx.beginPath()
    s.data.forEach((v, i) => {
      const x = padX + (i / Math.max(n - 1, 1)) * (w - padX * 2)
      const y = padY + (1 - (v - min) / span) * (h - padY * 2)
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)
    })
    ctx.stroke()
  })
  // 图例
  ctx.font = '9px sans-serif'
  ctx.textAlign = 'left'
  let lx = 4
  seriesArr.forEach(s => {
    ctx.fillStyle = s.color
    ctx.fillRect(lx, 2, 8, 3)
    ctx.fillStyle = textColor(canvas)
    ctx.fillText(s.name, lx + 11, 7)
    lx += 11 + ctx.measureText(s.name).width + 10
  })
}

const drawDiverging = (canvas, value) => {
  const { ctx, w, h } = setupCanvas(canvas)
  const cx = w / 2
  // 中轴线
  ctx.strokeStyle = 'rgba(106,120,160,0.35)'
  ctx.beginPath()
  ctx.moveTo(cx, 6)
  ctx.lineTo(cx, h - 6)
  ctx.stroke()
  if (typeof value !== 'number' || !isFinite(value)) return
  const scale = 30 // ΔT 最大映射半宽像素按 0.001°C
  const bw = Math.max(Math.min(Math.abs(value) * 20000, w / 2 - 10), value !== 0 ? 3 : 0)
  const color = value < 0 ? '#00d9ff' : '#ff4757'
  ctx.fillStyle = color
  ctx.globalAlpha = 0.85
  if (value <= 0) ctx.fillRect(cx - bw, h * 0.3, bw, h * 0.4)
  else ctx.fillRect(cx, h * 0.3, bw, h * 0.4)
  ctx.globalAlpha = 1
  ctx.font = '10px sans-serif'
  ctx.fillStyle = textColor(canvas)
  ctx.textAlign = 'center'
  ctx.fillText(`${value > 0 ? '+' : ''}${value.toFixed(4)}°C`, cx, 12)
  ctx.fillStyle = color
  ctx.fillText(value <= 0 ? '◀ 降温' : '升温 ▶', cx, h - 4)
}

// 本地简化模型没有时间序列时，按指数松弛解 T(t)=Teq+(T0−Teq)e^(−t/τ) 合成曲线
// 弛豫时间 τ = CE/B ≈ 2.08e8/2.15 秒 ≈ 3.1 年（与后端欧拉积分的收敛尺度一致）
const synthSeries = (teq, t0, years = 30) => {
  const tau = 3.07
  return Array.from({ length: years + 1 }, (_, i) => teq + (t0 - teq) * Math.exp(-i / tau))
}

const temperatureSeries = (scenario, teqFallback) => {
  const s = results.value?.[scenario]?.temperature_series
  if (Array.isArray(s) && s.length) return s
  const teq = results.value?.[scenario]?.equilibrium_temp ?? teqFallback
  return synthSeries(teq, params.value?.initial_temp ?? 15.0)
}

const drawAllCharts = () => {
  const d = derived.value
  const r = results.value
  const cyan = '#00d9ff', blue = '#4a9eff', orange = '#ff9d00', green = '#00ff9d', red = '#ff4757'

  // 0 能量平衡：辐射各分量柱状图
  if (stageCanvases[0]) {
    drawBars(stageCanvases[0], d ? [
      { label: '基准', v: d.absorbedBase, color: blue },
      { label: '光伏', v: d.absorbedPv, color: cyan },
      { label: 'CO₂', v: d.co2Forcing, color: orange },
      { label: '外逸', v: d.outgoingBase, color: '#764ba2' }
    ] : [])
  }
  // 1 光学特性：反照率水平条
  if (stageCanvases[1]) {
    drawHBars(stageCanvases[1], d ? [
      { label: '基准αₚ', v: d.albedoBase, color: blue },
      { label: '光伏αₚ', v: d.albedoPv, color: cyan }
    ] : [])
  }
  // 2 温升：温度演变双曲线（本地模型无序列时合成指数松弛曲线）
  if (stageCanvases[2]) {
    drawLines(stageCanvases[2], [
      { name: '基准', data: temperatureSeries('baseline', 15.0), color: blue },
      { name: '光伏', data: temperatureSeries('pv_scenario', 15.0), color: green }
    ])
  }
  // 3 减排：CO₂浓度对比
  if (stageCanvases[3]) {
    drawBars(stageCanvases[3], d ? [
      { label: '当前', v: d.co2Current, color: orange },
      { label: '光伏', v: d.co2After, color: green }
    ] : [])
  }
  // 4 综合评估：ΔT 发散条
  if (stageCanvases[4]) {
    drawDiverging(stageCanvases[4], r?.comparison?.temperature_change)
  }
  // 横幅缩略趋势图
  if (sparkCanvas.value) {
    drawLines(sparkCanvas.value, [
      { name: '', data: temperatureSeries('pv_scenario', 15.0), color: cyan }
    ])
  }
}

const redraw = () => nextTick(drawAllCharts)

watch([results, activeStage], redraw)
onMounted(redraw)

let resizeHandler = () => redraw()
onMounted(() => window.addEventListener('resize', resizeHandler))
onBeforeUnmount(() => window.removeEventListener('resize', resizeHandler))
</script>

<style scoped>
.engine-center {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md, 14px);
  margin-bottom: var(--spacing-lg, 20px);
}

/* ============== 顶部横幅 ============== */
.engine-banner {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: var(--spacing-md, 14px);
  padding: var(--spacing-md, 14px) var(--spacing-lg, 20px);
  background: var(--bg-secondary, #131829);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-lg, 10px);
}

.banner-side {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 12px;
  min-width: 0;
}

.banner-side.right {
  align-items: flex-end;
}

.side-row {
  display: flex;
  gap: 8px;
  align-items: baseline;
}

.side-label {
  color: var(--text-tertiary, #6a78a0);
  flex-shrink: 0;
}

.side-value {
  color: var(--text-secondary, #a8b3cf);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.side-value.blink {
  color: var(--color-cyan, #00d9ff);
  animation: blink 1s infinite;
}

@keyframes blink {
  50% { opacity: 0.4; }
}

.banner-title {
  position: relative;
  text-align: center;
  padding: 14px 34px;
}

.banner-main {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 2px;
  background: linear-gradient(90deg, var(--color-cyan, #00d9ff), var(--color-blue, #4a9eff));
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.banner-sub {
  margin-top: 6px;
  font-size: 11px;
  color: var(--text-tertiary, #6a78a0);
  letter-spacing: 4px;
}

.banner-corner {
  position: absolute;
  width: 14px;
  height: 14px;
  border: 2px solid var(--color-cyan, #00d9ff);
}

.banner-corner.tl { top: 0; left: 0; border-right: none; border-bottom: none; }
.banner-corner.tr { top: 0; right: 0; border-left: none; border-bottom: none; }
.banner-corner.bl { bottom: 0; left: 0; border-right: none; border-top: none; }
.banner-corner.br { bottom: 0; right: 0; border-left: none; border-top: none; }

.banner-spark {
  width: 150px;
  height: 34px;
}

/* ============== 流水线 ============== */
.pipeline {
  display: flex;
  align-items: stretch;
  gap: 4px;
}

.stage-card {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  padding: var(--spacing-md, 14px);
  background: var(--bg-secondary, #131829);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-lg, 10px);
  transition: border-color 0.3s, box-shadow 0.3s, transform 0.3s;
}

.stage-card.idle {
  opacity: 0.75;
}

.stage-card.running {
  border-color: var(--color-cyan, #00d9ff);
  box-shadow: var(--shadow-glow-cyan, 0 0 20px rgba(0, 217, 255, 0.3));
  transform: translateY(-3px);
}

.stage-card.complete {
  border-color: var(--color-green, #00ff9d);
}

.stage-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 10px;
}

.stage-index {
  color: var(--text-tertiary, #6a78a0);
  letter-spacing: 1px;
}

.stage-status {
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
}

.stage-status.idle {
  color: var(--text-tertiary, #6a78a0);
  background: var(--bg-tertiary, #1a1f38);
}

.stage-status.running {
  color: var(--color-cyan, #00d9ff);
  background: rgba(0, 217, 255, 0.12);
  animation: blink 1s infinite;
}

.stage-status.complete {
  color: var(--color-green, #00ff9d);
  background: rgba(0, 255, 157, 0.12);
}

.stage-icon {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 40px;
  margin: 10px 0 6px;
  color: var(--color-cyan, #00d9ff);
  filter: drop-shadow(0 0 6px rgba(0, 217, 255, 0.35));
}

.stage-title {
  text-align: center;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary, #e8ecf4);
}

.stage-desc {
  text-align: center;
  font-size: 11px;
  color: var(--text-tertiary, #6a78a0);
  margin: 4px 0 10px;
  min-height: 15px;
}

.stage-chart {
  width: 100%;
  height: 74px;
  background: var(--bg-primary, #0a0e27);
  border: 1px solid var(--border-secondary, #3a4a6c);
  border-radius: var(--radius-md, 6px);
  color: var(--text-tertiary, #6a78a0);
}

.stage-kpis {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.kpi {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  font-size: 11px;
}

.kpi-label {
  color: var(--text-tertiary, #6a78a0);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kpi-value {
  color: var(--text-primary, #e8ecf4);
  font-family: 'Consolas', 'Courier New', monospace;
  font-weight: 600;
  white-space: nowrap;
}

.kpi-value.tone-cool { color: var(--color-cyan, #00d9ff); }
.kpi-value.tone-warm { color: var(--color-red, #ff4757); }

/* ============== 流程箭头 ============== */
.pipeline-arrow {
  align-self: center;
  color: var(--text-tertiary, #6a78a0);
  opacity: 0.4;
  flex-shrink: 0;
  transition: all 0.3s;
}

.pipeline-arrow.active {
  color: var(--color-cyan, #00d9ff);
  opacity: 1;
  filter: drop-shadow(0 0 6px rgba(0, 217, 255, 0.8));
}

/* ============== 底部信息条 ============== */
.engine-footer {
  display: flex;
  gap: var(--spacing-md, 14px);
  padding: var(--spacing-sm, 10px) var(--spacing-lg, 20px);
  background: var(--bg-secondary, #131829);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-lg, 10px);
}

.footer-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 3px;
  text-align: center;
  border-right: 1px solid var(--border-secondary, #3a4a6c);
}

.footer-item:last-child {
  border-right: none;
}

.footer-label {
  font-size: 11px;
  color: var(--text-tertiary, #6a78a0);
}

.footer-value {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary, #e8ecf4);
  font-family: 'Consolas', 'Courier New', monospace;
}

.footer-value.tone-cool { color: var(--color-green, #00ff9d); }
.footer-value.tone-warm { color: var(--color-red, #ff4757); }

/* 响应式：窄屏时流水线换行 */
@media (max-width: 1100px) {
  .pipeline {
    flex-wrap: wrap;
  }
  .stage-card {
    flex: 1 1 30%;
  }
  .pipeline-arrow {
    display: none;
  }
  .engine-footer {
    flex-wrap: wrap;
  }
  .footer-item {
    flex: 1 1 30%;
    border-right: none;
  }
  .banner-side.left .side-row:nth-child(3) {
    display: none;
  }
}
</style>
