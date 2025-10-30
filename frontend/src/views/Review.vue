<template>
  <div class="review-page">
    <section class="review-hero">
      <div class="hero-layer hero-layer--primary"></div>
      <div class="hero-layer hero-layer--accent"></div>
      <div class="hero-body">
        <div class="hero-content">
          <p class="hero-eyebrow">智能复习 · 聚焦记忆</p>
          <h1 class="hero-title">{{ heroTitle }}</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
        </div>
        <div class="hero-stats">
          <div
            v-for="item in heroMetrics"
            :key="item.label"
            class="hero-stat"
          >
            <el-icon :style="{ color: item.color }">
              <component :is="item.icon" />
            </el-icon>
            <div class="stat-meta">
              <span class="stat-value">{{ item.value }}</span>
              <span class="stat-label">{{ item.label }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <main class="review-main">
      <div v-if="!loading && currentSchedule" class="review-layout">
        <el-card class="review-card">
          <div class="card-header">
            <span class="progress-chip">第 {{ currentIndex + 1 }} 个 · 共 {{ totalReviews }}</span>
            <el-tag v-if="showAnswer" type="success" effect="plain">记忆检验中</el-tag>
          </div>

          <div class="card-body">
            <div class="word-area">
              <span class="word-label">今日复习词汇</span>
              <h1 class="word">{{ currentSchedule.word.word }}</h1>

              <div v-if="showAnswer" class="answer-area">
                <div class="pronunciation" v-if="pronunciations.length">
                  <span v-for="item in pronunciations" :key="item.label">{{ item.label }} {{ item.value }}</span>
                </div>
                <div class="definition">
                  <div class="definition-head">
                    <el-tag type="info">{{ currentSchedule.word.part_of_speech }}</el-tag>
                    <span class="memory-tag">{{ memoryScore }}</span>
                  </div>
                  <p>{{ currentSchedule.word.definition }}</p>
                </div>
                <div v-if="examples.length" class="examples">
                  <h3>例句</h3>
                  <div v-for="example in examples" :key="example.id" class="example-item">
                    <p class="example-en">{{ example.sentence_en }}</p>
                    <p class="example-cn">{{ example.sentence_cn }}</p>
                  </div>
                </div>
              </div>

              <div v-else class="hint">
                <p>先回忆含义和例句，再点击下方按钮核对答案。</p>
                <el-button type="primary" round @click="showAnswer = true">显示答案</el-button>
              </div>
            </div>
          </div>

          <div class="card-footer">
            <div class="footer-progress">
              <span>进度 {{ currentIndex + 1 }} / {{ totalReviews }}</span>
              <el-progress :percentage="progressPercentage" :color="progressColor" :show-text="false" />
            </div>
            <div v-if="showAnswer" class="footer-actions">
              <el-button type="danger" plain size="large" @click="submitReview(false)">
                <el-icon><Close /></el-icon>
                不认识
              </el-button>
              <el-button type="success" size="large" @click="submitReview(true)">
                <el-icon><Check /></el-icon>
                认识
              </el-button>
            </div>
            <p v-else class="footer-tip">熟练掌握后再揭晓答案，可以显著提升长时记忆。</p>
          </div>
        </el-card>

        <aside class="review-sidebar">
          <el-card class="side-card progress-card">
            <div class="progress-ring">
              <el-progress type="dashboard" :percentage="progressPercentage" :color="progressColor" :stroke-width="10" />
            </div>
            <div class="progress-meta">
              <span class="progress-title">完成进度</span>
              <p>{{ currentIndex + 1 }} / {{ totalReviews }} 个 · 剩余 {{ remainingCount }} 个</p>
            </div>
          </el-card>

          <el-card class="side-card metrics-card">
            <div
              v-for="item in sessionStats"
              :key="item.label"
              class="session-stat"
            >
              <span class="session-label">{{ item.label }}</span>
              <span class="session-value">{{ item.value }}</span>
            </div>
          </el-card>

          <el-card class="side-card tip-card">
            <div class="tip-header">
              <el-icon><ChatLineRound /></el-icon>
              <span>复习建议</span>
            </div>
            <p class="tip-text">{{ sessionTip }}</p>
          </el-card>
        </aside>
      </div>

      <div v-else-if="loading" class="state-block">
        <el-icon class="is-loading" :size="52"><Loading /></el-icon>
        <p>正在为你准备复习任务...</p>
      </div>

      <el-result
        v-else
        icon="success"
        title="今日复习任务已完成"
        sub-title="继续保持节奏，可以前往学习新词或再次巩固难点。"
        class="state-result"
      >
        <template #extra>
          <el-button type="primary" round @click="router.push('/home')">返回首页</el-button>
        </template>
      </el-result>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { reviewAPI } from '@/api/review'
import { ElMessage } from 'element-plus'
import {
  Collection,
  Clock,
  TrendCharts,
  ChatLineRound,
  Check,
  Close,
  Loading
} from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(true)
const schedules = ref([])
const currentIndex = ref(0)
const showAnswer = ref(false)
const correctCount = ref(0)
const incorrectCount = ref(0)

const currentSchedule = computed(() => schedules.value[currentIndex.value])
const totalReviews = computed(() => schedules.value.length)

const pronunciations = computed(() => {
  if (!currentSchedule.value?.word) return []
  const entries = []
  if (currentSchedule.value.word.pronunciation_us) {
    entries.push({ label: '美音', value: `[${currentSchedule.value.word.pronunciation_us}]` })
  }
  if (currentSchedule.value.word.pronunciation_uk) {
    entries.push({ label: '英音', value: `[${currentSchedule.value.word.pronunciation_uk}]` })
  }
  return entries
})

const examples = computed(() => currentSchedule.value?.word?.examples || [])

const answeredCount = computed(() => correctCount.value + incorrectCount.value)

const accuracy = computed(() => {
  if (!answeredCount.value) return 0
  return Math.round((correctCount.value / answeredCount.value) * 100)
})

const progressPercentage = computed(() => {
  if (!totalReviews.value) return 0
  return Math.min(100, Math.round(((currentIndex.value + 1) / totalReviews.value) * 100))
})

const progressColor = computed(() => {
  if (progressPercentage.value < 50) return '#F56C6C'
  if (progressPercentage.value < 100) return '#E6A23C'
  return '#67C23A'
})

const remainingCount = computed(() => {
  if (!totalReviews.value) return 0
  return Math.max(totalReviews.value - (currentIndex.value + 1), 0)
})

const memoryScore = computed(() => {
  if (!answeredCount.value) return '初次巩固'
  if (accuracy.value >= 85) return '保持出色记忆'
  if (accuracy.value >= 60) return '继续加油'
  return '建议重点复习'
})

const heroTitle = computed(() => {
  if (!totalReviews.value) return '今日无需复习'
  if (progressPercentage.value === 100) return '复习进度完成'
  return '复习清单已准备就绪'
})

const heroSubtitle = computed(() => {
  if (!totalReviews.value) {
    return '趁现在巩固一下重点单词或前往学习新内容。'
  }
  return `共 ${totalReviews.value} 个词待复习，完成后系统会根据表现调整下次提醒。`
})

const heroMetrics = computed(() => [
  {
    label: '今日待复习',
    value: `${totalReviews.value} 词`,
    icon: Collection,
    color: '#6366f1'
  },
  {
    label: '已完成',
    value: `${answeredCount.value} 词`,
    icon: Clock,
    color: '#10b981'
  },
  {
    label: '当前准确率',
    value: `${accuracy.value}%`,
    icon: TrendCharts,
    color: '#f97316'
  }
])

const sessionStats = computed(() => [
  { label: '剩余任务', value: `${remainingCount.value} 词` },
  { label: '正确次数', value: `${correctCount.value} 次` },
  { label: '待巩固', value: `${incorrectCount.value} 次` }
])

const sessionTip = computed(() => {
  if (!totalReviews.value) {
    return '今天无需复习，可以前往学习新词或回顾昨日错词。'
  }
  if (accuracy.value >= 85 && answeredCount.value >= 3) {
    return '表现优秀！尝试把单词放入语境中复述，加深记忆印象。'
  }
  if (accuracy.value < 60 && answeredCount.value >= 3) {
    return '建议在 24 小时内再次复习错词，配合造句能大幅提升记忆。'
  }
  return '坚持「先回忆再核对」的流程，能有效延长记忆保鲜期。'
})

const loadTodayReviews = async () => {
  loading.value = true
  try {
    const response = await reviewAPI.getTodayReview()
    schedules.value = response.schedules || []
    currentIndex.value = 0
    showAnswer.value = false
    correctCount.value = 0
    incorrectCount.value = 0
    if (schedules.value.length === 0) {
      ElMessage.info('今日复习任务已完成')
    }
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const submitReview = async (isCorrect) => {
  if (!currentSchedule.value) return
  try {
    await reviewAPI.submitReview({
      word_id: currentSchedule.value.word_id,
      is_correct: isCorrect
    })

    if (isCorrect) {
      correctCount.value += 1
    } else {
      incorrectCount.value += 1
    }

    if (currentIndex.value < totalReviews.value - 1) {
      currentIndex.value += 1
      showAnswer.value = false
    } else {
      ElMessage.success('复习完成！')
      router.push('/home')
    }
  } catch (error) {
    ElMessage.error('提交失败')
  }
}

onMounted(() => {
  loadTodayReviews()
})
</script>

<style scoped>
.review-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(118, 75, 162, 0.08), rgba(102, 126, 234, 0.04));
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.review-hero {
  position: relative;
  overflow: hidden;
  padding: 48px 0;
}

.hero-layer {
  position: absolute;
  inset: 0;
  opacity: 0.85;
}

.hero-layer--primary {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.14), rgba(118, 75, 162, 0.18));
}

.hero-layer--accent {
  background: radial-gradient(circle at 18% 22%, rgba(59, 130, 246, 0.18), transparent 58%);
}

.hero-body {
  position: relative;
  z-index: 1;
  width: min(100%, calc(var(--content-max-width) + 120px));
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 48px;
  padding: 0 clamp(20px, 5vw, 40px);
}

.hero-content {
  display: flex;
  flex-direction: column;
  gap: 18px;
  max-width: 520px;
}

.hero-eyebrow {
  text-transform: uppercase;
  letter-spacing: 2px;
  font-size: 13px;
  color: #6366f1;
  font-weight: 600;
}

.hero-title {
  margin: 0;
  font-size: clamp(30px, 4vw, 40px);
  color: #0f172a;
  line-height: 1.25;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  line-height: 1.6;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px 30px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 24px 48px rgba(59, 130, 246, 0.18);
}

.hero-stat {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.hero-stat .el-icon {
  font-size: 26px;
}

.stat-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #0f172a;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
}

.review-main {
  width: min(100%, var(--content-max-width));
  margin: 0 auto 52px;
  padding: 0 clamp(20px, 5vw, 40px);
}

.review-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(0, 0.85fr);
  gap: 28px;
  align-items: start;
}

.review-card,
.side-card {
  border: none;
  border-radius: 26px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.16);
}

.review-card {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 26px 28px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.progress-chip {
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(99, 102, 241, 0.12);
  color: #4338ca;
  font-weight: 600;
  font-size: 13px;
}

.card-body {
  padding: 0 6px;
}

.word-area {
  display: flex;
  flex-direction: column;
  gap: 22px;
  text-align: center;
}

.word-label {
  font-size: 13px;
  letter-spacing: 2px;
  color: #94a3b8;
  text-transform: uppercase;
}

.word {
  margin: 0;
  font-size: clamp(34px, 6vw, 56px);
  font-weight: 700;
  color: #0f172a;
}

.answer-area {
  display: flex;
  flex-direction: column;
  gap: 20px;
  text-align: left;
  max-width: 640px;
  margin: 0 auto;
}

.pronunciation {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  color: #64748b;
  font-size: 16px;
}

.definition {
  background: rgba(244, 246, 255, 0.86);
  border-radius: 18px;
  padding: 20px 24px;
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.08);
}

.definition-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.memory-tag {
  font-size: 13px;
  color: #2563eb;
  font-weight: 600;
}

.definition p {
  margin: 16px 0 0;
  color: #1e293b;
  font-size: 18px;
  line-height: 1.7;
}

.examples {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.examples h3 {
  margin: 0;
  font-size: 16px;
  color: #334155;
}

.example-item {
  background: rgba(99, 102, 241, 0.12);
  border-radius: 16px;
  padding: 16px 18px;
}

.example-en {
  margin: 0 0 6px;
  font-size: 16px;
  font-weight: 600;
  color: #1f2937;
}

.example-cn {
  margin: 0;
  font-size: 14px;
  color: #64748b;
}

.hint {
  background: rgba(99, 102, 241, 0.08);
  border-radius: 18px;
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  align-items: center;
  color: #475569;
}

.card-footer {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding-top: 18px;
  border-top: 1px solid rgba(99, 102, 241, 0.12);
}

.footer-progress {
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #64748b;
}

.footer-actions {
  display: flex;
  justify-content: center;
  gap: 18px;
  flex-wrap: wrap;
}

.footer-tip {
  margin: 0;
  font-size: 13px;
  color: #94a3b8;
  text-align: center;
}

.review-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.progress-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 24px 20px;
}

.progress-ring {
  width: 140px;
  height: 140px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.progress-meta {
  text-align: center;
  color: #334155;
}

.progress-title {
  display: block;
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 6px;
}

.metrics-card {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  padding: 20px;
}

.session-stat {
  background: rgba(248, 250, 255, 0.9);
  border-radius: 16px;
  padding: 16px 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  text-align: center;
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.08);
}

.session-label {
  font-size: 12px;
  color: #94a3b8;
  letter-spacing: 1px;
  text-transform: uppercase;
}

.session-value {
  font-size: 18px;
  font-weight: 600;
  color: #0f172a;
}

.tip-card {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 22px 24px;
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

.state-block {
  padding: 80px 20px;
  text-align: center;
  color: #64748b;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.state-result {
  background: rgba(255, 255, 255, 0.94);
  border-radius: 26px;
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.16);
  padding: 40px 0;
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    width: 100%;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .review-layout {
    grid-template-columns: 1fr;
  }

  .review-sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .side-card {
    flex: 1 1 280px;
  }
}

@media (max-width: 768px) {
  .review-hero {
    padding: 36px 0;
  }

  .review-card {
    padding: 22px;
  }

  .word {
    font-size: clamp(30px, 8vw, 44px);
  }

  .footer-actions {
    flex-direction: column;
  }

  .metrics-card {
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  }
}

@media (max-width: 480px) {
  .hero-stats {
    padding: 20px;
  }

  .progress-card {
    padding: 20px 16px;
  }

  .progress-ring {
    width: 120px;
    height: 120px;
  }
}
</style>

