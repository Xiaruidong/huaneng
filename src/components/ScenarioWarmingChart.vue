<template>
  <div class="scenario-warming">
    <div class="panel-header">
      <h3 class="panel-title">
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round">
          <path d="M3 20h18"/><path d="M4 16l5-6 4 4 7-9"/>
        </svg>
        多情景温升对比
      </h3>
      <span class="panel-hint">绿色曲线 = 当前面板材料参数（实时联动）· 黑/蓝/红为固定参照</span>
    </div>

    <!-- 情景控制 -->
    <div class="control-row">
      <div class="control-item">
        <label class="control-label">铺设面积: {{ areaWan }} 万 km²</label>
        <input v-model.number="areaWan" type="range" min="50" max="400" step="10" class="area-slider" />
      </div>
      <div class="control-item">
        <label class="control-label">建设工期: {{ scheduleYears }} 年</label>
        <select v-model.number="scheduleYears" class="schedule-select">
          <option :value="40">40 年</option>
          <option :value="50">50 年</option>
          <option :value="60">60 年</option>
          <option :value="70">70 年</option>
          <option :value="80">80 年</option>
          <option :value="90">90 年</option>
        </select>
      </div>
      <div class="control-note">
        上排 = 当前政策路径；下排 = 2070年实现碳中和（温度停止上升）；
        左列陆地 / 右列海洋；绿线材料取左侧面板 反照率{{ params.albedo_pv }} / 效率{{ (params.pv_efficiency * 100).toFixed(0) }}%
      </div>
    </div>

    <div class="charts-grid">
      <div class="chart-card">
        <div class="chart-title">(a) 陆地 α{{ params.albedo_land }} · 当前政策</div>
        <div ref="chartA" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">(b) 海洋 · 当前政策</div>
        <div ref="chartB" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">(c) 陆地 α{{ params.albedo_land }} · 2070碳中和</div>
        <div ref="chartC" class="chart-box"></div>
      </div>
      <div class="chart-card">
        <div class="chart-title">(d) 海洋 · 2070碳中和</div>
        <div ref="chartD" class="chart-box"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { useSimulation } from '@/composables/useSimulation'
import {
  YEAR_START, YEAR_END, baselineTemp, carbonNeutralTemp, scenarioCurve, scenarioConfig,
  REF_TRADITIONAL, REF_MIRROR
} from '@/utils/scenarioModel'

const { simulationState, updateParams } = useSimulation()
const params = computed(() => simulationState.params)

// 铺设面积（万km²）与第一屏覆盖率双向联动：ratio = 面积/地球表面积(5.1e8 km²)
// 组件可能在页面隐藏后才挂载，初始值需从全局参数读取
const AREA_PER_RATIO = 51000 // 万km² per unit coverage_ratio
const areaWan = ref(Math.round((simulationState.params.coverage_ratio ?? 0.00392) * AREA_PER_RATIO))

// 建设工期（年）：输入参数，2020年起线性建设至满铺；同步到共享配置供AI报告读取
const scheduleYears = ref(scenarioConfig.scheduleYears)
watch(scheduleYears, (v) => { scenarioConfig.scheduleYears = v })

// 滑块 → 全局参数（联动第一屏：预览计算 + 通知参数面板）
watch(areaWan, (w) => {
  const ratio = w / AREA_PER_RATIO
  updateParams({ coverage_ratio: ratio })
  window.dispatchEvent(new CustomEvent('coverage-updated', { detail: { coverage_ratio: ratio } }))
})

// 第一屏"开始计算"后 → 同步滑块
watch(() => params.value.coverage_ratio, (c) => {
  const w = Math.round(c * AREA_PER_RATIO)
  if (w >= 10 && Math.abs(w - areaWan.value) >= 1) areaWan.value = w
})

const chartA = ref(null)
const chartB = ref(null)
const chartC = ref(null)
const chartD = ref(null)
const charts = []
let sizeTimer = null

// ============== 模型（共享自 @/utils/scenarioModel，与AI报告数据同源） ==============

// 下垫面参数（En-Cn 2026）。陆地区域的反照率取第一屏"陆地反照率"输入
// （随地表类型预设 沙漠/草原/森林/城市 变化），辐照度按沙漠资源取值；海洋固定
const surfaceOf = (key) => key === 'desert'
  ? { albedo: params.value.albedo_land ?? 0.40, irradiance: 1650, name: '陆地' }
  : { albedo: 0.081, irradiance: 1250, name: '海洋' }

// 按当前面积与下垫面计算某材料的温升轨迹
const curveFor = (material, surfaceKey, scheduleYears, opts) =>
  scenarioCurve(material, surfaceOf(surfaceKey), areaWan.value, scheduleYears, opts)

// ============== ECharts 配置 ==============
const COLORS = {
  baseline: '#a8b3cf', traditional: '#4a9eff', hrpv: '#00ff9d', mirror: '#ff4757'
}

const makeSeries = (curve, color, name, dash = false) => ({
  name,
  type: 'line',
  showSymbol: false,
  data: curve.years.map((y, i) => [y, curve.temps[i]]),
  lineStyle: { color, width: 2, type: dash ? 'dashed' : 'solid' },
  itemStyle: { color },
  endLabel: {
    show: true,
    formatter: (p) => `${p.value[1].toFixed(2)}℃`,
    color,
    fontSize: 10,
    distance: 4
  },
  labelLayout: { moveOverlap: 'shiftY' }
})

const buildOption = (surfaceKey, scheduleYears, showLegend, carbonNeutral = false) => {
  const greenMat = { albedo: params.value.albedo_pv, efficiency: params.value.pv_efficiency }
  const opts = carbonNeutral ? { carbonNeutral: true } : {}
  const green = curveFor(greenMat, surfaceKey, scheduleYears, opts)
  const blue = curveFor(REF_TRADITIONAL, surfaceKey, scheduleYears, opts)
  const red = curveFor(REF_MIRROR, surfaceKey, scheduleYears, opts)
  // 基线：上排为当前政策路径，下排（碳中和）在2070年值处走平
  const baseFn = carbonNeutral ? carbonNeutralTemp : baselineTemp
  const baseline = { years: green.years, temps: green.years.map(baseFn) }

  return {
    backgroundColor: 'transparent',
    grid: { left: 44, right: 46, top: showLegend ? 32 : 14, bottom: 24 },
    legend: showLegend
      ? { top: 2, textStyle: { color: '#a8b3cf', fontSize: 10 }, itemWidth: 16 }
      : undefined,
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(19,24,41,0.92)',
      borderColor: '#2a3a5c',
      textStyle: { color: '#e8ecf4', fontSize: 11 },
      valueFormatter: (v) => (typeof v === 'number' ? v.toFixed(3) + ' ℃' : v)
    },
    xAxis: {
      type: 'value',
      min: YEAR_START,
      max: YEAR_END,
      axisLine: { lineStyle: { color: '#2a3a5c' } },
      axisLabel: { color: '#6a78a0', fontSize: 10, formatter: (v) => `${v}` }
    },
    yAxis: {
      type: 'value',
      min: 1.0,
      max: 2.3,
      axisLine: { lineStyle: { color: '#2a3a5c' } },
      axisLabel: { color: '#6a78a0', fontSize: 10 },
      splitLine: { lineStyle: { color: 'rgba(42,58,92,0.4)' } }
    },
    series: [
      { ...makeSeries(baseline, COLORS.baseline, carbonNeutral ? '碳中和基线' : '当前政策路径', true), silent: false },
      makeSeries(blue, COLORS.traditional, '传统光伏(α0.16)'),
      makeSeries(green, COLORS.hrpv, 'HR-PV(α' + params.value.albedo_pv + ')'),
      makeSeries(red, COLORS.mirror, '镜面(α0.95)'),
      {
        // 2℃温控目标线
        name: '2℃目标',
        type: 'line',
        markLine: {
          silent: true,
          symbol: 'none',
          data: [{ yAxis: 2.0, label: { formatter: '2℃ line', color: '#a8b3cf', fontSize: 9, position: 'insideStartTop' } }],
          lineStyle: { color: '#a8b3cf', type: 'dotted', opacity: 0.7 }
        },
        data: []
      },
      {
        // 1.5℃温控目标线
        name: '1.5℃目标',
        type: 'line',
        markLine: {
          silent: true,
          symbol: 'none',
          data: [{ yAxis: 1.5, label: { formatter: '1.5℃ line', color: '#a8b3cf', fontSize: 9, position: 'insideStartBottom' } }],
          lineStyle: { color: '#a8b3cf', type: 'dotted', opacity: 0.7 }
        },
        data: []
      }
    ]
  }
}

const updateCharts = () => {
  if (charts.length < 4) return
  charts[0].setOption(buildOption('desert', scheduleYears.value, true, false), true)
  charts[1].setOption(buildOption('ocean', scheduleYears.value, true, false), true)
  charts[2].setOption(buildOption('desert', scheduleYears.value, true, true), true)
  charts[3].setOption(buildOption('ocean', scheduleYears.value, true, true), true)
}

onMounted(async () => {
  await nextTick()
  for (const el of [chartA, chartB, chartC, chartD]) {
    charts.push(echarts.init(el.value))
  }
  updateCharts()

  // 页面用v-show切换，挂载时容器隐藏（宽度0）。轮询检测：
  // 面板变为可见且宽度变化时，丢弃旧实例重新按实际尺寸初始化
  sizeTimer = setInterval(() => {
    const box = chartA.value
    if (!box || !box.offsetParent) return // 仍隐藏
    const w = box.clientWidth
    if (w > 0 && Math.abs(charts[0]?.getWidth() - w) > 2) {
      charts.forEach(c => c.dispose())
      charts.length = 0
      for (const el of [chartA, chartB, chartC, chartD]) {
        charts.push(echarts.init(el.value))
      }
      updateCharts()
    }
  }, 600)
})

// 面板材料参数或面积变化时，绿色曲线实时重算
watch([params, areaWan, scheduleYears], updateCharts, { deep: true })

const handleResize = () => charts.forEach(c => c.resize())
onMounted(() => window.addEventListener('resize', handleResize))
onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  clearInterval(sizeTimer)
  charts.forEach(c => c.dispose())
})
</script>

<style scoped>
.scenario-warming {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md, 14px);
  padding: var(--spacing-lg, 18px);
  background: var(--bg-secondary, #131829);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-lg, 10px);
  margin-bottom: var(--spacing-lg, 20px);
}

.panel-header {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.panel-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary, #e8ecf4);
  margin: 0;
}

.panel-title svg {
  color: var(--color-cyan, #00d9ff);
  flex-shrink: 0;
}

.panel-hint {
  font-size: 12px;
  color: var(--text-tertiary, #6a78a0);
}

.control-row {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg, 18px);
  flex-wrap: wrap;
}

.control-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.control-label {
  font-size: 12px;
  color: var(--color-cyan, #00d9ff);
  font-family: 'Consolas', monospace;
}

.area-slider {
  width: 240px;
  accent-color: #00d9ff;
  cursor: pointer;
}

.schedule-select {
  padding: 4px 10px;
  background: var(--bg-primary, #0a0e27);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-md, 6px);
  color: var(--color-cyan, #00d9ff);
  font-size: 13px;
  cursor: pointer;
}

.control-note {
  font-size: 11px;
  color: var(--text-tertiary, #6a78a0);
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-md, 14px);
}

.chart-card {
  background: var(--bg-primary, #0a0e27);
  border: 1px solid var(--border-secondary, #3a4a6c);
  border-radius: var(--radius-md, 6px);
  padding: 10px 8px 6px;
}

.chart-title {
  font-size: 12px;
  color: var(--text-secondary, #a8b3cf);
  padding-left: 8px;
  margin-bottom: 2px;
}

.chart-box {
  width: 100%;
  height: 240px;
}

@media (max-width: 1100px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
}
</style>
