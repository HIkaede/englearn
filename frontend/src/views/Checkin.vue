<template>
  <div class="checkin-page">
    <section class="checkin-hero">
      <div class="hero-layer hero-layer--primary"></div>
      <div class="hero-layer hero-layer--accent"></div>
      <div class="hero-body">
        <div class="hero-intro">
          <p class="hero-eyebrow">每日坚持 · 见证成长</p>
          <h1 class="hero-title">{{ heroTitle }}</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
          <div class="hero-chips">
            <span class="hero-chip">
              <el-icon><Calendar /></el-icon>
              连续 {{ stats.continuous_days }} 天
            </span>
            <span class="hero-chip hero-chip--alt">
              <el-icon><Clock /></el-icon>
              累计 {{ totalHours }} 小时
            </span>
          </div>
        </div>
        <div class="hero-metrics">
          <div
            v-for="item in heroHighlights"
            :key="item.label"
            class="hero-metric"
          >
            <el-icon :style="{ color: item.color }">
              <component :is="item.icon" />
            </el-icon>
            <div class="metric-meta">
              <span class="metric-value">{{ item.value }}</span>
              <span class="metric-label">{{ item.label }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <main class="checkin-main">
      <div class="checkin-layout">
        <el-card class="checkin-card">
          <template #header>
            <div class="card-heading">
              <div>
                <h2>{{ todayCheckin.checked_in ? '今日打卡详情' : '填写今日学习记录' }}</h2>
                <p>{{ todayCheckin.checked_in ? '坚持完成了今天的计划，太棒了！' : '记录每一次进步，生成更聪明的学习建议。' }}</p>
              </div>
              <el-tag v-if="todayCheckin.checked_in" type="success" effect="dark">今日已打卡</el-tag>
            </div>
          </template>

          <div v-if="!todayCheckin.checked_in" class="checkin-form">
            <el-form :model="checkinForm" label-width="96px" class="form-grid">
              <el-form-item label="学习单词">
                <div class="input-with-unit">
                  <el-input-number v-model="checkinForm.words_learned" :min="0" />
                  <span class="unit-text">个</span>
                </div>
              </el-form-item>
              <el-form-item label="复习单词">
                <div class="input-with-unit">
                  <el-input-number v-model="checkinForm.words_reviewed" :min="0" />
                  <span class="unit-text">个</span>
                </div>
              </el-form-item>
              <el-form-item label="学习时长">
                <div class="input-with-unit">
                  <el-input-number v-model="checkinForm.study_duration" :min="0" />
                  <span class="unit-text">分钟</span>
                </div>
              </el-form-item>
              <el-form-item label="今日心得">
                <el-input
                  v-model="checkinForm.note"
                  type="textarea"
                  :rows="3"
                  maxlength="200"
                  show-word-limit
                  placeholder="记录今天的收获与灵感..."
                />
              </el-form-item>
            </el-form>
            <div class="form-footer">
              <span class="form-tip">填写真实数据有助于系统精准推荐复习节奏。</span>
              <el-button type="primary" size="large" round @click="handleCheckin" :loading="loading">
                立即打卡
              </el-button>
            </div>
          </div>

          <div v-else class="checkin-summary">
            <el-descriptions :column="2" border class="summary-descriptions">
              <el-descriptions-item label="学习单词">
                {{ todayCheckin.checkin.words_learned }} 个
              </el-descriptions-item>
              <el-descriptions-item label="复习单词">
                {{ todayCheckin.checkin.words_reviewed }} 个
              </el-descriptions-item>
              <el-descriptions-item label="学习时长">
                {{ todayCheckin.checkin.study_duration }} 分钟
              </el-descriptions-item>
              <el-descriptions-item label="打卡时间">
                {{ formatTime(todayCheckin.checkin.created_at) }}
              </el-descriptions-item>
              <el-descriptions-item label="学习心得" :span="2">
                {{ todayCheckin.checkin.note || '暂无记录' }}
              </el-descriptions-item>
            </el-descriptions>
            <div class="summary-highlight">
              <span class="summary-title">今日亮点</span>
              <p>{{ summaryHighlight }}</p>
            </div>
          </div>
        </el-card>

        <aside class="checkin-sidebar">
          <el-card
            v-for="card in insightCards"
            :key="card.label"
            class="side-card insight-card"
          >
            <div class="insight-icon" :style="{ background: card.tint }">
              <el-icon :style="{ color: card.color }">
                <component :is="card.icon" />
              </el-icon>
            </div>
            <div class="insight-meta">
              <span class="insight-label">{{ card.label }}</span>
              <span class="insight-value">{{ card.value }}</span>
              <p class="insight-desc">{{ card.description }}</p>
            </div>
          </el-card>

          <el-card class="side-card tip-card">
            <div class="tip-header">
              <el-icon><ChatLineRound /></el-icon>
              <span>今日建议</span>
            </div>
            <p class="tip-text">{{ dailyTip }}</p>
            <div class="tip-badges">
              <span class="tip-badge">科学间隔</span>
              <span class="tip-badge">轻松保持节奏</span>
            </div>
          </el-card>
        </aside>
      </div>

      <el-card class="calendar-card">
        <template #header>
          <div class="calendar-header">
            <div>
              <h3>打卡日历</h3>
              <p>回顾 {{ currentMonth }} 月的坚持轨迹</p>
            </div>
            <div class="month-switcher">
              <el-button @click="changeMonth(-1)" circle>
                <el-icon><ArrowLeft /></el-icon>
              </el-button>
              <span class="month-label">{{ currentYear }} 年 {{ currentMonth }} 月</span>
              <el-button @click="changeMonth(1)" circle>
                <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>
        </template>

        <div class="calendar-wrapper">
          <el-calendar v-model="calendarDate">
            <template #date-cell="{ data }">
              <div class="calendar-day" :class="{ 'is-active': isCheckedIn(data.day) }">
                <span>{{ data.day.split('-').slice(2).join('-') }}</span>
                <el-icon v-if="isCheckedIn(data.day)" class="calendar-mark"><CircleCheck /></el-icon>
              </div>
            </template>
          </el-calendar>
        </div>
      </el-card>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { checkinAPI } from '@/api/checkin'
import { ElMessage } from 'element-plus'
import {
  Calendar,
  TrendCharts,
  Clock,
  CircleCheck,
  ChatLineRound,
  ArrowLeft,
  ArrowRight
} from '@element-plus/icons-vue'

const loading = ref(false)
const todayCheckin = reactive({
  checked_in: false,
  checkin: null
})

const checkinForm = reactive({
  words_learned: 0,
  words_reviewed: 0,
  study_duration: 0,
  note: ''
})

const stats = reactive({
  total_days: 0,
  continuous_days: 0,
  month_checkins: 0,
  total_duration: 0
})

const calendarDate = ref(new Date())
const currentYear = computed(() => calendarDate.value.getFullYear())
const currentMonth = computed(() => calendarDate.value.getMonth() + 1)
const calendarData = ref({})

const totalHours = computed(() => {
  if (!stats.total_duration) return 0
  return Math.max(0, Math.round(stats.total_duration / 60))
})

const averageSession = computed(() => {
  if (!stats.total_days) return 0
  return Math.round(stats.total_duration / stats.total_days)
})

const daysInCurrentMonth = computed(() => new Date(currentYear.value, currentMonth.value, 0).getDate())

const nextStreakMilestone = computed(() => {
  const step = 7
  const remainder = stats.continuous_days % step
  return remainder === 0 ? step : step - remainder
})

const heroTitle = computed(() => (todayCheckin.checked_in ? '今日打卡完成' : '记录今日的学习能量'))

const heroSubtitle = computed(() => {
  if (todayCheckin.checked_in && todayCheckin.checkin) {
    return `今天学习了 ${todayCheckin.checkin.words_learned} 个新词，复习 ${todayCheckin.checkin.words_reviewed} 个词，太棒了！`
  }
  return '三分钟填写数据，帮助系统为你制定更聪明的复习节奏。'
})

const heroHighlights = computed(() => [
  {
    label: '累计打卡',
    value: `${stats.total_days} 天`,
    icon: Calendar,
    color: '#6366f1'
  },
  {
    label: '本月完成',
    value: `${stats.month_checkins} 天`,
    icon: TrendCharts,
    color: '#22c55e'
  },
  {
    label: '总学习时长',
    value: `${totalHours.value} 小时`,
    icon: Clock,
    color: '#f97316'
  }
])

const insightCards = computed(() => [
  {
    label: '连续打卡',
    value: `${stats.continuous_days} 天`,
    icon: TrendCharts,
    color: '#22c55e',
    tint: 'rgba(34, 197, 94, 0.16)',
    description: `再坚持 ${nextStreakMilestone.value} 天，将刷新连胜纪录。`
  },
  {
    label: '本月执行力',
    value: `${stats.month_checkins} / ${daysInCurrentMonth.value} 天`,
    icon: Calendar,
    color: '#6366f1',
    tint: 'rgba(99, 102, 241, 0.16)',
    description: `距离满勤还差 ${Math.max(0, daysInCurrentMonth.value - stats.month_checkins)} 天。`
  },
  {
    label: '平均学习时长',
    value: `${averageSession.value} 分钟`,
    icon: Clock,
    color: '#f97316',
    tint: 'rgba(249, 115, 22, 0.16)',
    description: '保持稳定投入，让记忆效果稳步提升。'
  }
])

const summaryHighlight = computed(() => {
  if (!todayCheckin.checked_in || !todayCheckin.checkin) {
    return '完成打卡后，这里会自动生成专属学习亮点。'
  }
  const { words_learned, words_reviewed, study_duration } = todayCheckin.checkin
  return `学习了 ${words_learned} 个新词，复习 ${words_reviewed} 个单词，共投入 ${study_duration} 分钟。`
})

const dailyTip = computed(() => {
  const tips = [
    '将新学单词拆成主题记忆，睡前快速回顾一遍更易巩固。',
    '复习时尝试用单词造句，让记忆从被动转为主动。',
    '保持短而高频的复习节奏，能显著降低遗忘率。',
    '打卡后简单复盘，筛选出需要二次巩固的重点。'
  ]
  const index = stats.continuous_days % tips.length
  return tips[index]
})

const formatTime = (timeStr) => {
  return new Date(timeStr).toLocaleString('zh-CN')
}

const loadTodayCheckin = async () => {
  try {
    const response = await checkinAPI.getTodayCheckin()
    todayCheckin.checked_in = response.checked_in
    todayCheckin.checkin = response.checkin
  } catch (error) {
    console.error('Failed to load today checkin:', error)
  }
}

const loadStats = async () => {
  try {
    const response = await checkinAPI.getCheckinStats()
    Object.assign(stats, response)
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

const loadCalendar = async () => {
  try {
    const response = await checkinAPI.getCheckinCalendar(currentYear.value, currentMonth.value)
    calendarData.value = response.calendar || {}
  } catch (error) {
    console.error('Failed to load calendar:', error)
  }
}

const isCheckedIn = (date) => !!calendarData.value[date]

const changeMonth = (delta) => {
  const newDate = new Date(calendarDate.value)
  newDate.setMonth(newDate.getMonth() + delta)
  calendarDate.value = newDate
  loadCalendar()
}

const handleCheckin = async () => {
  loading.value = true
  try {
    await checkinAPI.checkin(checkinForm)
    ElMessage.success('打卡成功！')
    await Promise.all([loadTodayCheckin(), loadStats(), loadCalendar()])
  } catch (error) {
    console.error('Checkin failed:', error)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await Promise.all([loadTodayCheckin(), loadStats(), loadCalendar()])
})
</script>

<style scoped>
.checkin-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(118, 75, 162, 0.08), rgba(102, 126, 234, 0.04));
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.checkin-hero {
  position: relative;
  overflow: hidden;
  padding: 52px 0;
}

.hero-layer {
  position: absolute;
  inset: 0;
  opacity: 0.8;
}

.hero-layer--primary {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.12), rgba(118, 75, 162, 0.2));
}

.hero-layer--accent {
  background: radial-gradient(circle at 20% 20%, rgba(59, 130, 246, 0.22), transparent 60%);
}

.hero-body {
  position: relative;
  z-index: 1;
  width: min(100%, calc(var(--content-max-width) + 140px));
  margin: 0 auto;
  display: flex;
  align-items: center;
  gap: 56px;
  padding: 0 clamp(20px, 5vw, 40px);
}

.hero-intro {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero-eyebrow {
  font-size: 14px;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: #6366f1;
  font-weight: 600;
}

.hero-title {
  margin: 0;
  font-size: clamp(30px, 4.2vw, 42px);
  color: #0f172a;
  line-height: 1.25;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  max-width: 520px;
}

.hero-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hero-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 18px 32px rgba(15, 23, 42, 0.12);
  color: #4338ca;
  font-weight: 600;
}

.hero-chip--alt {
  background: rgba(16, 185, 129, 0.12);
  color: #047857;
}

.hero-metrics {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 28px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 24px 48px rgba(59, 130, 246, 0.18);
}

.hero-metric {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.hero-metric .el-icon {
  font-size: 28px;
}

.metric-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.metric-value {
  font-size: 22px;
  font-weight: 600;
  color: #0f172a;
}

.metric-label {
  font-size: 14px;
  color: #64748b;
}

.checkin-main {
  width: min(100%, var(--content-max-width));
  margin: 0 auto 56px;
  padding: 0 clamp(20px, 5vw, 40px);
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.checkin-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(0, 0.9fr);
  gap: 28px;
  align-items: start;
}

.checkin-card,
.side-card,
.calendar-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.16);
}

.card-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
}

.card-heading h2 {
  margin: 0;
  font-size: 22px;
  color: #0f172a;
}

.card-heading p {
  margin: 4px 0 0;
  color: #64748b;
  font-size: 14px;
}

.checkin-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 24px 6px 6px;
}

.form-grid {
  display: grid;
  gap: 18px;
}

.input-with-unit {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.unit-text {
  font-size: 14px;
  color: #64748b;
}

.form-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(99, 102, 241, 0.12);
}

.form-tip {
  font-size: 13px;
  color: #94a3b8;
}

.checkin-summary {
  display: flex;
  flex-direction: column;
  gap: 22px;
  padding: 6px 6px 24px;
}

.summary-descriptions {
  border-radius: 18px;
  overflow: hidden;
}

.summary-highlight {
  background: rgba(59, 130, 246, 0.08);
  border-radius: 18px;
  padding: 18px 20px;
}

.summary-title {
  font-weight: 600;
  color: #2563eb;
}

.summary-highlight p {
  margin: 6px 0 0;
  color: #0f172a;
  font-size: 15px;
}

.checkin-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.insight-card {
  display: flex;
  gap: 18px;
  padding: 20px;
}

.insight-icon {
  width: 56px;
  height: 56px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.insight-icon .el-icon {
  font-size: 26px;
}

.insight-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.insight-label {
  font-size: 14px;
  color: #64748b;
}

.insight-value {
  font-size: 20px;
  font-weight: 600;
  color: #0f172a;
}

.insight-desc {
  margin: 0;
  font-size: 13px;
  color: #94a3b8;
}

.tip-card {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px 22px;
}

.tip-header {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #6366f1;
  font-weight: 600;
}

.tip-text {
  margin: 0;
  color: #334155;
  line-height: 1.6;
}

.tip-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tip-badge {
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(99, 102, 241, 0.12);
  color: #4338ca;
  font-size: 12px;
  font-weight: 600;
}

.calendar-card {
  padding-bottom: 12px;
}

.calendar-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
}

.calendar-header h3 {
  margin: 0;
  font-size: 20px;
  color: #0f172a;
}

.calendar-header p {
  margin: 6px 0 0;
  color: #64748b;
  font-size: 14px;
}

.month-switcher {
  display: inline-flex;
  align-items: center;
  gap: 14px;
}

.month-label {
  font-weight: 600;
  color: #334155;
}

.calendar-wrapper {
  max-width: 100%;
  overflow-x: auto;
}

.calendar-day {
  position: relative;
  min-height: 82px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 16px;
  transition: transform 0.2s ease, background 0.2s ease;
}

.calendar-day:hover {
  transform: translateY(-3px);
}

.calendar-day.is-active {
  background: rgba(99, 102, 241, 0.16);
}

.calendar-mark {
  color: #22c55e;
  font-size: 18px;
  margin-top: 8px;
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-metrics {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .checkin-layout {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .checkin-hero {
    padding: 38px 0;
  }

  .hero-metrics {
    padding: 22px;
  }

  .checkin-main {
    gap: 24px;
  }

  .card-heading {
    flex-direction: column;
    align-items: flex-start;
  }

  .checkin-summary,
  .checkin-form {
    padding: 12px 0 6px;
  }
}

@media (max-width: 480px) {
  .hero-chip {
    width: 100%;
    justify-content: center;
  }

  .calendar-day {
    min-height: 70px;
  }
}
</style>

