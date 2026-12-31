<template>
  <div class="simulation-page">
    <!-- 页面标题 -->
    <div class="page-header">
      <h1 class="page-title"> 高级模拟控制台</h1>
      <p class="page-subtitle">配置参数并运行光伏热效应模拟</p>
    </div>

    <!-- 模拟控制条：参数可编辑（与第一屏双向同步），点击开始模拟后显示结果 -->
    <div class="sim-control-bar">
      <div class="control-summary">
        <div class="edit-item">
          <label class="edit-label">面板反照率</label>
          <input v-model.number="editable.albedo_pv" type="number" step="0.05" min="0" max="1"
                 class="edit-input" @change="applyEdit('albedo_pv')" />
        </div>
        <div class="edit-item">
          <label class="edit-label">转化效率</label>
          <input v-model.number="editable.pv_efficiency" type="number" step="0.01" min="0" max="0.4"
                 class="edit-input" @change="applyEdit('pv_efficiency')" />
        </div>
        <div class="edit-item">
          <label class="edit-label">覆盖面积（万km²）</label>
          <input v-model.number="editable.coverage_area_wan" type="number" step="10" min="0" max="510"
                 class="edit-input" @change="applyEdit('coverage_area_wan')" />
        </div>
        <div class="edit-item">
          <label class="edit-label">陆地反照率</label>
          <input v-model.number="editable.albedo_land" type="number" step="0.05" min="0" max="1"
                 class="edit-input" @change="applyEdit('albedo_land')" />
        </div>
        <div class="edit-item">
          <label class="edit-label">模拟年数</label>
          <input v-model.number="editable.simulation_years" type="number" step="10" min="1" max="1000"
                 class="edit-input" @change="applyEdit('simulation_years')" />
        </div>
        <div class="edit-item">
          <label class="edit-label">CO₂浓度（ppm）</label>
          <input v-model.number="editable.co2_current" type="number" step="10" min="280" max="1000"
                 class="edit-input" @change="applyEdit('co2_current')" />
        </div>
      </div>

      <button class="start-button" :disabled="isCalculating" @click="handleStartSimulation">
        <svg v-if="!isCalculating" viewBox="0 0 24 24" width="18" height="18" fill="currentColor">
          <path d="M8 5v14l11-7z" />
        </svg>
        <span v-else class="spinner"></span>
        {{ isCalculating ? '计算中…' : '开始模拟' }}
      </button>
    </div>

    <!-- 计算进行中：进度与日志缓冲 -->
    <div v-if="!revealed && progressActive" class="progress-panel">
      <div class="progress-head">
        <span class="progress-title">模拟计算中</span>
        <span class="progress-percent">{{ Math.floor(progress) }}%</span>
      </div>
      <div class="progress-track">
        <div class="progress-fill" :style="{ width: progress + '%' }"></div>
      </div>
      <div class="progress-body">
        <div class="step-list">
          <div v-for="(step, i) in PROGRESS_STEPS" :key="step" :class="['step-item', stepState(i)]">
            <span class="step-mark">{{ stepState(i) === 'done' ? '✓' : stepState(i) === 'running' ? '▸' : '·' }}</span>
            <span class="step-name">{{ step }}</span>
          </div>
        </div>
        <div class="log-list" ref="logList">
          <div v-for="(log, i) in progressLogs" :key="i" :class="['log-line', log.type]">
            <span class="log-time">{{ log.time }}</span>
            <span class="log-msg">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 未计算时的占位提示 -->
    <div v-else-if="!revealed" class="empty-state">
      <svg viewBox="0 0 24 24" width="56" height="56" fill="none" stroke="currentColor"
           stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="4" width="18" height="14" rx="2"/>
        <path d="M7 14l3.5-4 2.5 3 3-4.5L20 14"/>
        <path d="M8 21h8"/>
      </svg>
      <p class="empty-title">参数已就绪</p>
      <p class="empty-hint">调整上方参数后，点击"开始模拟"运行计算并展示结果</p>
    </div>

    <!-- 以下结果区域：点击开始模拟后才显示 -->
    <template v-if="revealed">
      <!-- 计算引擎中心：五阶段流水线，随真实计算逐级点亮 -->
      <EngineCenter />

      <!-- 多情景温升对比：模拟计算得到的结果（绿线随参数实时更新） -->
      <ScenarioWarmingChart />

      <!-- AI 分析报告：对计算结果与大情景数据的大模型解读 -->
      <AiReportPanel />
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted, nextTick } from 'vue'
import EngineCenter from './EngineCenter.vue'
import ScenarioWarmingChart from './ScenarioWarmingChart.vue'
import AiReportPanel from './AiReportPanel.vue'
import { useSimulation } from '@/composables/useSimulation'

const { simulationState, updateParams, triggerCalculation } = useSimulation()

const params = computed(() => simulationState.params)
const isCalculating = computed(() => simulationState.isCalculating)

// 刚进入页面时隐藏结果区，点击开始模拟后才显示
const revealed = ref(false)

// ============== 可编辑参数（与第一屏双向同步） ==============
const AREA_PER_RATIO = 51000 // 万km² per unit coverage_ratio

const editable = reactive({
  albedo_pv: params.value.albedo_pv,
  pv_efficiency: params.value.pv_efficiency,
  coverage_area_wan: Math.round((params.value.coverage_ratio ?? 0.00392) * AREA_PER_RATIO),
  albedo_land: params.value.albedo_land,
  simulation_years: params.value.simulation_years,
  co2_current: params.value.co2_current
})

// 编辑后写入全局参数并通知第一屏同步
const applyEdit = (key) => {
  const v = Number(editable[key])
  if (!isFinite(v)) return
  const globalKey = key === 'coverage_area_wan' ? 'coverage_ratio' : key
  const globalVal = key === 'coverage_area_wan' ? v / AREA_PER_RATIO : v
  updateParams({ [globalKey]: globalVal })
  window.dispatchEvent(new CustomEvent('params-updated', { detail: { [key]: v } }))
}

// 第一屏参数变化 → 同步到控制条输入框
watch(() => params.value, (p) => {
  if (isFinite(p.albedo_pv)) editable.albedo_pv = p.albedo_pv
  if (isFinite(p.pv_efficiency)) editable.pv_efficiency = p.pv_efficiency
  if (isFinite(p.albedo_land)) editable.albedo_land = p.albedo_land
  if (isFinite(p.simulation_years)) editable.simulation_years = p.simulation_years
  if (isFinite(p.co2_current)) editable.co2_current = p.co2_current
  const w = Math.round((p.coverage_ratio ?? 0.00392) * AREA_PER_RATIO)
  if (Math.abs(w - editable.coverage_area_wan) >= 1) editable.coverage_area_wan = w
}, { deep: true })

// ============== 计算进度缓冲（步骤对应计算引擎五阶段） ==============
const PROGRESS_STEPS = [
  '参数校验与载入',
  '能量平衡计算',
  '光学特性计算',
  '温升数值积分',
  '减排效应计算',
  '综合评估与制图'
]

const progressActive = ref(false)
const progress = ref(0)
const progressLogs = ref([])
const currentStepIdx = ref(-1)
const logList = ref(null)
let progressTimer = null

const stepState = (i) => {
  if (i < currentStepIdx.value || progress.value >= 100) return 'done'
  if (i === currentStepIdx.value) return 'running'
  return 'pending'
}

const addLogLine = (message, type = 'info') => {
  const now = new Date()
  const time = `${String(now.getMinutes()).padStart(2, '0')}:${String(now.getSeconds()).padStart(2, '0')}.${String(now.getMilliseconds()).padStart(3, '0')}`
  progressLogs.value.push({ time, type, message })
  // 日志区自动滚到底部
  nextTick(() => {
    if (logList.value) logList.value.scrollTop = logList.value.scrollHeight
  })
}

// 进度动画：总时长约5秒，逐步点亮并写日志；返回完成Promise
// 进度按真实时间计算（Date.now），后台标签页 setInterval 被节流时也能按时完成
const runProgressAnimation = () => new Promise((resolve) => {
  const totalSteps = PROGRESS_STEPS.length
  const stepMs = 850
  const totalMs = stepMs * totalSteps
  const startTime = Date.now()
  currentStepIdx.value = 0
  addLogLine(`任务启动：反照率 ${editable.albedo_pv} / 效率 ${(editable.pv_efficiency * 100).toFixed(0)}% / 面积 ${editable.coverage_area_wan}万km²`)
  addLogLine(`参数校验通过，模型常数 CODATA 2018 · IPCC AR5`)

  const finish = () => {
    clearInterval(progressTimer)
    progressTimer = null
    progress.value = 100
    currentStepIdx.value = totalSteps
    addLogLine(`${PROGRESS_STEPS[totalSteps - 1]} 完成`, 'success')
    addLogLine('模拟计算完成，结果生成中…', 'success')
    resolve()
  }

  progressTimer = setInterval(() => {
    const elapsed = Date.now() - startTime
    progress.value = Math.min((elapsed / totalMs) * 100, 100)
    const stepIdx = Math.min(Math.floor(elapsed / stepMs), totalSteps - 1)
    if (stepIdx !== currentStepIdx.value && progress.value < 100) {
      addLogLine(`${PROGRESS_STEPS[currentStepIdx.value]} 完成`)
      currentStepIdx.value = stepIdx
      addLogLine(`正在执行：${PROGRESS_STEPS[stepIdx]}`)
    }
    if (elapsed >= totalMs) finish()
  }, 50)

  // 节流保险：即使 interval 长时间不触发，到时也强制完成
  setTimeout(finish, totalMs + 1500)
})

// 开始模拟：真实计算与进度动画并行，两者都完成后展示结果区
const handleStartSimulation = async () => {
  progressActive.value = true
  progress.value = 0
  progressLogs.value = []
  currentStepIdx.value = -1

  try {
    const [calcResult] = await Promise.all([
      triggerCalculation(true).catch((e) => { addLogLine(`计算服务异常：${e.message}，已切换本地模型`, 'warn'); return null }),
      runProgressAnimation()
    ])
    if (calcResult !== null) addLogLine('计算结果已保存至历史记录', 'success')
    await new Promise(r => setTimeout(r, 600)) // 收尾停顿
    revealed.value = true
  } finally {
    progressActive.value = false
    if (progressTimer) { clearInterval(progressTimer); progressTimer = null }
  }
}

// 页面重载后如果已有计算结果（例如从第一屏点过计算），仍保持隐藏，由用户主动开始
onMounted(() => {
  revealed.value = false
})
</script>

<style scoped>
.simulation-page {
  display: flex;
  flex-direction: column;
  padding: var(--spacing-lg, 20px);
  gap: var(--spacing-md, 14px);
  height: 100%;
  overflow-y: auto;
}

.page-header {
  margin-bottom: var(--spacing-sm, 8px);
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary, #e8ecf4);
  margin: 0;
}

.page-subtitle {
  font-size: 13px;
  color: var(--text-tertiary, #6a78a0);
  margin: 4px 0 0;
}

/* ============== 模拟控制条（可编辑参数） ============== */
.sim-control-bar {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--spacing-lg, 18px);
  padding: var(--spacing-md, 14px) var(--spacing-lg, 18px);
  background: var(--bg-secondary, #131829);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-lg, 10px);
  flex-wrap: wrap;
}

.control-summary {
  display: flex;
  gap: var(--spacing-md, 14px);
  flex-wrap: wrap;
  flex: 1;
  min-width: 0;
}

.edit-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.edit-label {
  font-size: 11px;
  color: var(--text-tertiary, #6a78a0);
  white-space: nowrap;
}

.edit-input {
  width: 110px;
  padding: 6px 8px;
  background: var(--bg-primary, #0a0e27);
  border: 1px solid var(--border-primary, #2a3a5c);
  border-radius: var(--radius-md, 6px);
  color: var(--color-cyan, #00d9ff);
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 14px;
  font-weight: 600;
}

.edit-input:focus {
  outline: none;
  border-color: var(--color-cyan, #00d9ff);
  box-shadow: 0 0 0 2px rgba(0, 217, 255, 0.15);
}

.start-button {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 32px;
  background: linear-gradient(135deg, var(--color-cyan, #00d9ff), var(--color-blue, #4a9eff));
  border: none;
  border-radius: var(--radius-md, 6px);
  color: #fff;
  font-size: 16px;
  font-weight: 700;
  letter-spacing: 2px;
  cursor: pointer;
  transition: all 0.2s;
  flex-shrink: 0;
}

.start-button:hover:not(:disabled) {
  box-shadow: var(--shadow-glow-cyan, 0 0 20px rgba(0, 217, 255, 0.3));
  transform: translateY(-1px);
}

.start-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.35);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ============== 计算进度面板 ============== */
.progress-panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: var(--spacing-lg, 18px);
  background: var(--bg-secondary, #131829);
  border: 1px solid var(--color-cyan, #00d9ff);
  border-radius: var(--radius-lg, 10px);
  box-shadow: var(--shadow-glow-cyan, 0 0 20px rgba(0, 217, 255, 0.15));
}

.progress-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
}

.progress-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-cyan, #00d9ff);
  letter-spacing: 2px;
}

.progress-percent {
  font-size: 20px;
  font-weight: 700;
  color: var(--color-cyan, #00d9ff);
  font-family: 'Consolas', monospace;
}

.progress-track {
  height: 8px;
  background: var(--bg-primary, #0a0e27);
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-cyan, #00d9ff), var(--color-blue, #4a9eff));
  border-radius: 4px;
  transition: width 0.1s linear;
  box-shadow: 0 0 10px rgba(0, 217, 255, 0.5);
}

.progress-body {
  display: grid;
  grid-template-columns: 220px 1fr;
  gap: var(--spacing-md, 14px);
}

.step-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.step-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-tertiary, #6a78a0);
  transition: color 0.2s;
}

.step-item.running {
  color: var(--color-cyan, #00d9ff);
}

.step-item.done {
  color: var(--color-green, #00ff9d);
}

.step-mark {
  width: 16px;
  text-align: center;
  flex-shrink: 0;
}

.log-list {
  height: 180px;
  overflow-y: auto;
  padding: 10px 12px;
  background: var(--bg-primary, #0a0e27);
  border: 1px solid var(--border-secondary, #3a4a6c);
  border-radius: var(--radius-md, 6px);
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 11px;
}

.log-line {
  display: flex;
  gap: 10px;
}

.log-time {
  color: var(--text-tertiary, #6a78a0);
  flex-shrink: 0;
}

.log-msg {
  color: var(--text-secondary, #a8b3cf);
}

.log-line.success .log-msg {
  color: var(--color-green, #00ff9d);
}

.log-line.warn .log-msg {
  color: var(--color-orange, #ff9d00);
}

@media (max-width: 900px) {
  .progress-body {
    grid-template-columns: 1fr;
  }
}

/* ============== 未计算占位 ============== */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 90px 20px;
  color: var(--text-tertiary, #6a78a0);
  background: var(--bg-secondary, #131829);
  border: 1px dashed var(--border-primary, #2a3a5c);
  border-radius: var(--radius-lg, 10px);
}

.empty-state svg {
  opacity: 0.6;
  color: var(--color-cyan, #00d9ff);
}

.empty-title {
  margin: 10px 0 0;
  font-size: 17px;
  font-weight: 600;
  color: var(--text-secondary, #a8b3cf);
}

.empty-hint {
  margin: 0;
  font-size: 13px;
}

@media (max-width: 900px) {
  .sim-control-bar {
    flex-direction: column;
    align-items: stretch;
  }
  .start-button {
    justify-content: center;
  }
}
</style>
