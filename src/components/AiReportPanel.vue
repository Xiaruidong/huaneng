<template>
  <div class="ai-report-panel">
    <div class="panel-header">
      <h3 class="panel-title">
        <svg class="panel-title-icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">
          <rect x="6" y="3" width="12" height="18" rx="2"/>
          <path d="M9 8h6M9 12h6M9 16h4"/>
        </svg>
        AI 分析报告
      </h3>
      <span class="panel-hint">基于 DeepSeek 大模型解读当前计算结果</span>
    </div>

    <!-- 操作区 -->
    <div class="action-row">
      <button class="report-btn" :disabled="!canGenerate || generating" @click="generateReport">
        {{ generating ? '分析中…' : '生成分析报告' }}
      </button>
      <span v-if="hasKey" class="key-status">✓ Key 已配置（.env）</span>
      <span v-else class="key-status warn">未配置 Key · 点击后输出本地标准化报告</span>
      <button v-if="report && !generating" class="report-btn ghost" @click="copyReport">复制</button>
      <button v-if="report && !generating" class="report-btn ghost" @click="exportReport">导出 .md</button>
    </div>

    <!-- 错误提示 -->
    <div v-if="error" class="report-error">{{ error }}</div>

    <!-- 报告内容 -->
    <div v-if="generating" class="report-loading">
      <span class="loading-dot"></span>
      <span class="loading-dot"></span>
      <span class="loading-dot"></span>
      <span style="margin-left: 10px;">大模型正在分析计算结果…</span>
    </div>

    <div v-else-if="report" class="report-body">
      <div class="report-meta">
        生成时间 {{ generatedAt }} · 数据来源：{{ sourceLabel }} · 参数快照与当前界面一致
      </div>
      <div v-if="isStale" class="stale-banner">
        <span>参数已修改、模拟结果已更新，当前报告基于历史快照</span>
        <button class="stale-refresh" @click="generateReport">重新生成</button>
      </div>
      <div class="report-text md-body" v-html="renderedReport"></div>
    </div>

    <div v-else class="report-empty">
      点击"生成分析报告"，由大模型对能量平衡、反照率效应、温升与减排结果进行综合解读。
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useSimulation } from '@/composables/useSimulation'
import { scenarioSummary, scenarioConfig } from '@/utils/scenarioModel'
import { buildLocalReport } from '@/utils/localReport'

const { simulationState } = useSimulation()

const API_URL = 'https://api.deepseek.com/chat/completions'
const MODEL = 'deepseek-chat'

// Key 来自项目根目录 .env 的 VITE_DEEPSEEK_API_KEY（构建/启动时注入）
const savedKey = (import.meta.env.VITE_DEEPSEEK_API_KEY || '').trim()
const hasKey = computed(() => !!savedKey)

const generating = ref(false)
const report = ref('')
const error = ref('')
const generatedAt = ref('')

// 生成报告时的计算结果对象引用；模拟重算后该对象被替换，即可判定报告过期
let reportSnapshot = null
const isStale = computed(() => !!report.value && simulationState.results !== reportSnapshot)

const canGenerate = computed(() => !!simulationState.results)

const sourceLabel = computed(() =>
  simulationState.calculationSource === 'ebm' ? 'EBM数值积分模型' : '解析平衡模型'
)

// 轻量Markdown渲染：先转义HTML，再转换标题/加粗/列表/段落
const escapeHtml = (s) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

const renderMarkdown = (md) => {
  const lines = escapeHtml(md).split(/\r?\n/)
  const out = []
  let listType = null // 'ul' | 'ol'
  const closeList = () => {
    if (listType) { out.push(`</${listType}>`); listType = null }
  }

  for (const raw of lines) {
    const line = raw.trimEnd()
    const heading = line.match(/^(#{1,4})\s+(.*)$/)
    const ulItem = line.match(/^\s*[-*•]\s+(.*)$/)
    const olItem = line.match(/^\s*\d+[.、)]\s+(.*)$/)

    if (heading) {
      closeList()
      const level = Math.min(heading[1].length + 1, 4) // # → h2，## → h3
      out.push(`<h${level}>${heading[2]}</h${level}>`)
    } else if (ulItem) {
      if (listType !== 'ul') { closeList(); out.push('<ul>'); listType = 'ul' }
      out.push(`<li>${ulItem[1]}</li>`)
    } else if (olItem) {
      if (listType !== 'ol') { closeList(); out.push('<ol>'); listType = 'ol' }
      out.push(`<li>${olItem[1]}</li>`)
    } else if (line === '') {
      closeList()
    } else {
      closeList()
      out.push(`<p>${line}</p>`)
    }
  }
  closeList()

  return out
    .join('')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(?<!\*)\*([^*\n]+)\*(?!\*)/g, '<em>$1</em>')
}

const renderedReport = computed(() => report.value ? renderMarkdown(report.value) : '')

// 组装提示词：参数 + 单点计算结果 + 多情景对比数据 + 输出要求
const buildPrompt = () => {
  const p = simulationState.params
  const r = simulationState.results
  const cmp = r?.comparison || {}

  // 多情景温升对比数据（与模拟页四子图曲线完全同源同值）
  const areaWan = Math.round((p.coverage_ratio ?? 0.00392) * 51000)
  const scenarioData = scenarioSummary(
    { albedo: p.albedo_pv, efficiency: p.pv_efficiency },
    p.albedo_land ?? 0.35,
    areaWan
  )

  const data = {
    '模型来源': sourceLabel.value,
    '输入参数': {
      '光伏面板反照率': p.albedo_pv,
      '覆盖面积(万km²)': areaWan,
      '光伏转化效率': p.pv_efficiency,
      '陆地反照率': p.albedo_land,
      '海洋反照率': p.albedo_ocean,
      'CO2浓度(ppm)': p.co2_current,
      '初始地表温度(°C)': p.initial_temp,
      '模拟年数': p.simulation_years
    },
    '单点计算结果(平衡态)': {
      '基准情景': {
        '平衡温度(°C)': r?.baseline?.equilibrium_temp,
        '行星反照率': r?.baseline?.planetary_albedo,
        '平衡时间(年)': r?.baseline?.equilibrium_time
      },
      '光伏情景': {
        '平衡温度(°C)': r?.pv_scenario?.equilibrium_temp,
        '行星反照率': r?.pv_scenario?.planetary_albedo,
        'CO2减排量(ppm)': r?.pv_scenario?.co2_reduction
      },
      '对比': {
        '温度变化(°C)': cmp.temperature_change,
        '反照率变化': cmp.albedo_change,
        '是否降温效应': cmp.cooling_effect,
        '等效辐射强迫(W/m²)': cmp.radiative_forcing ?? (cmp.temperature_change || 0) / 0.81,
        '外逸长波辐射变化(W/m²)': cmp.olr_change ?? 2.15 * (cmp.temperature_change || 0)
      }
    },
    '多情景温升对比(2020-2100演化轨迹)': {
      '说明': '铺设面积' + areaWan + '万km²，2020年起建；四子图=下垫面×建设工期；各值为2100年末端温升(°C)，政策基线为当前政策路径参照',
      '情景设置': {
        'HR-PV材料(反照率/效率)': [p.albedo_pv, p.pv_efficiency],
        '参照材料': { '传统光伏': [0.16, 0.23], '镜面': [0.95, 0] },
        '温控目标线': '2℃与1.5℃'
      },
      '四子图数据': scenarioData
    }
  }

  return [
    '你是气候物理与光伏能源领域的科研分析助手。请基于以下零维能量平衡模型（0D-EBM）计算结果',
    '与多情景温升对比数据，撰写一份中文分析报告，要求：',
    '1. 结构：# 摘要；## 1 能量平衡与辐射收支分析；## 2 光伏部署的反照率效应（SRM）；',
    '## 3 温度变化与气候效应；## 4 CO₂减排效应；## 5 多情景温升对比分析（重点：对比四子图中',
    'HR-PV与传统光伏、镜面、基线的2100年落点差异，说明政策情景（当前政策/2070碳中和）、下垫面',
    '（陆地/海洋）与建设工期的影响，评估2℃/1.5℃温控目标的达成情况）；## 6 综合评估与结论；## 7 模型局限性与进一步建议。',
    '2. 所有数值引用必须严格来自下方数据，保留4位小数，不得编造或外推数据之外的事实。',
    '3. 语言专业、面向科研用户，篇幅约800-1200字。',
    '4. 覆盖率等极小量级数字请用科学计数法表述并解释其物理含义。',
    '',
    '计算结果与多情景数据（JSON）：',
    JSON.stringify(data, null, 2)
  ].join('\n')
}

const generateReport = async () => {
  if (!canGenerate.value) return
  generating.value = true
  error.value = ''
  report.value = ''

  // 兜底分支：未配置 API Key 时直接输出本地标准化报告
  if (!hasKey.value) {
    try {
      await new Promise(r => setTimeout(r, 600))
      report.value = buildLocalReport(simulationState.params, simulationState.results)
      reportSnapshot = simulationState.results
      generatedAt.value = new Date().toLocaleString('zh-CN') + '（本地模板）'
    } finally {
      generating.value = false
    }
    return
  }

  try {
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${savedKey}`
      },
      body: JSON.stringify({
        model: MODEL,
        messages: [
          { role: 'system', content: '你是气候模拟数据分析专家，擅长撰写严谨的科研分析报告。' },
          { role: 'user', content: buildPrompt() }
        ],
        stream: false,
        temperature: 0.3,
        max_tokens: 2000
      })
    })

    if (response.status === 401) {
      throw new Error('API Key 无效或已过期，请检查后重新保存')
    }
    if (response.status === 402) {
      throw new Error('API 账户余额不足')
    }
    if (response.status === 429) {
      throw new Error('请求过于频繁，请稍后重试')
    }
    if (!response.ok) {
      const detail = await response.text().catch(() => '')
      throw new Error(`API 请求失败 (HTTP ${response.status})${detail ? '：' + detail.slice(0, 200) : ''}`)
    }

    const data = await response.json()
    const content = data?.choices?.[0]?.message?.content
    if (!content) throw new Error('API 返回内容为空，请重试')

    report.value = content
    reportSnapshot = simulationState.results
    generatedAt.value = new Date().toLocaleString('zh-CN')
  } catch (e) {
    if (e.name === 'TypeError') {
      error.value = '网络请求失败：无法连接 DeepSeek API，请检查网络连接'
    } else {
      error.value = e.message
    }
    // 兜底：在线生成失败时输出本地标准化报告，保证功能可用
    report.value = buildLocalReport(simulationState.params, simulationState.results)
    reportSnapshot = simulationState.results
    generatedAt.value = new Date().toLocaleString('zh-CN') + '（本地模板）'
    error.value = `${error.value}。已自动切换为本地标准化报告。`
  } finally {
    generating.value = false
  }
}

const copyReport = async () => {
  try {
    await navigator.clipboard.writeText(report.value)
    error.value = ''
  } catch {
    error.value = '复制失败，请手动选择文本复制'
  }
}

const exportReport = () => {
  const blob = new Blob([report.value], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `pv-climate-report-${Date.now()}.md`
  a.click()
  URL.revokeObjectURL(url)
}
</script>

<style scoped>
.ai-report-panel {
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

.panel-title-icon {
  color: var(--color-cyan, #00d9ff);
  flex-shrink: 0;
}

.panel-hint {
  font-size: 12px;
  color: var(--text-tertiary, #6a78a0);
}

.action-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.report-btn {
  padding: 10px 22px;
  background: linear-gradient(135deg, var(--color-cyan, #00d9ff), var(--color-blue, #4a9eff));
  border: none;
  border-radius: var(--radius-md, 6px);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.report-btn:hover:not(:disabled) {
  box-shadow: var(--shadow-glow-cyan, 0 0 20px rgba(0, 217, 255, 0.3));
}

.report-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.report-btn.ghost {
  background: transparent;
  border: 1px solid var(--border-primary, #2a3a5c);
  color: var(--text-secondary, #a8b3cf);
  font-weight: 400;
}

.key-status {
  font-size: 12px;
  color: var(--color-green, #00ff9d);
}

.key-status.warn {
  color: var(--color-orange, #ff9d00);
}

.report-error {
  padding: 10px 14px;
  background: rgba(255, 71, 87, 0.12);
  border: 1px solid rgba(255, 71, 87, 0.5);
  border-radius: var(--radius-md, 6px);
  color: var(--color-red, #ff4757);
  font-size: 13px;
}

.report-loading {
  display: flex;
  align-items: center;
  padding: 24px;
  color: var(--text-tertiary, #6a78a0);
  font-size: 14px;
}

.loading-dot {
  width: 8px;
  height: 8px;
  margin: 0 3px;
  border-radius: 50%;
  background: var(--color-cyan, #00d9ff);
  animation: pulse 1.2s infinite;
}

.loading-dot:nth-child(2) { animation-delay: 0.2s; }
.loading-dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes pulse {
  0%, 100% { opacity: 0.3; transform: scale(0.8); }
  50% { opacity: 1; transform: scale(1.2); }
}

.report-body {
  border: 1px solid var(--border-secondary, #3a4a6c);
  border-radius: var(--radius-md, 6px);
  background: var(--bg-primary, #0a0e27);
  overflow: hidden;
}

.report-meta {
  padding: 8px 14px;
  font-size: 11px;
  color: var(--text-tertiary, #6a78a0);
  border-bottom: 1px solid var(--border-secondary, #3a4a6c);
}

.stale-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 14px;
  background: rgba(255, 157, 0, 0.12);
  border-bottom: 1px solid rgba(255, 157, 0, 0.5);
  color: var(--color-orange, #ff9d00);
  font-size: 12px;
}

.stale-refresh {
  padding: 4px 12px;
  background: transparent;
  border: 1px solid var(--color-orange, #ff9d00);
  border-radius: var(--radius-md, 6px);
  color: var(--color-orange, #ff9d00);
  font-size: 12px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;
}

.stale-refresh:hover {
  background: rgba(255, 157, 0, 0.15);
}

.report-text {
  margin: 0;
  padding: 16px 20px;
  max-height: 420px;
  overflow-y: auto;
  word-break: break-word;
  font-size: 13px;
  line-height: 1.8;
  color: var(--text-primary, #e8ecf4);
}

/* Markdown渲染样式 */
.md-body h2 {
  margin: 14px 0 8px;
  padding-bottom: 6px;
  font-size: 15px;
  color: var(--color-cyan, #00d9ff);
  border-bottom: 1px solid var(--border-secondary, #3a4a6c);
}

.md-body h2:first-child {
  margin-top: 0;
}

.md-body h3 {
  margin: 12px 0 6px;
  font-size: 14px;
  color: var(--color-blue, #4a9eff);
}

.md-body h4 {
  margin: 10px 0 5px;
  font-size: 13px;
  color: var(--text-primary, #e8ecf4);
}

.md-body p {
  margin: 6px 0;
}

.md-body strong {
  color: var(--color-cyan, #00d9ff);
  font-weight: 600;
}

.md-body em {
  color: var(--text-secondary, #a8b3cf);
}

.md-body ul,
.md-body ol {
  margin: 6px 0;
  padding-left: 22px;
}

.md-body li {
  margin: 3px 0;
}

.report-empty {
  padding: 24px;
  text-align: center;
  color: var(--text-tertiary, #6a78a0);
  font-size: 13px;
  border: 1px dashed var(--border-primary, #2a3a5c);
  border-radius: var(--radius-md, 6px);
}
</style>
