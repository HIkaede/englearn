<template>
  <div class="learn-page">
    <section class="learn-hero">
      <div class="hero-layer hero-layer--glow"></div>
      <div class="hero-layer hero-layer--flare"></div>
      <div class="hero-body">
        <div class="hero-intro">
          <p class="hero-eyebrow">每日新词 · 智能学习</p>
          <h1 class="hero-title">{{ heroTitle }}</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
          <div class="hero-tags">
            <span class="hero-tag">
              <el-icon><Timer /></el-icon>
              今日任务 {{ totalWords }} 词
            </span>
            <span v-if="currentWord" class="hero-tag hero-tag--alt">
              <el-icon><Reading /></el-icon>
              当前 {{ currentWord.word }}
            </span>
          </div>
        </div>
        <div class="hero-stats">
          <div v-for="item in heroStats" :key="item.label" class="hero-stat">
            <div class="stat-icon" :style="{ background: item.tint }">
              <el-icon :style="{ color: item.color }">
                <component :is="item.icon" />
              </el-icon>
            </div>
            <div class="stat-meta">
              <span class="stat-value">{{ item.value }}</span>
              <span class="stat-label">{{ item.label }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <main class="learn-main">
      <div class="learn-layout">
        <el-card class="learn-card main-card">
          <div v-if="loading" class="state state--loading">
            <el-icon class="state-icon is-loading" :size="56"><Loading /></el-icon>
            <p>正在加载今日词表，请稍候…</p>
          </div>
          <el-empty v-else-if="!currentWord" description="今日学习任务已完成！" />
          <div v-else class="word-view">
            <div class="word-header">
              <div class="word-meta">
                <span class="word-index">第 {{ currentIndex + 1 }} / {{ totalWords }} 个</span>
                <el-tag type="info" round>{{ currentWord.part_of_speech }}</el-tag>
              </div>
              <h1 class="word-title">{{ currentWord.word }}</h1>
              <div class="word-pronunciation">
                <span v-if="currentWord.pronunciation_us">美 [{{ currentWord.pronunciation_us }}]</span>
                <span v-if="currentWord.pronunciation_uk" class="pronunciation-uk">英 [{{ currentWord.pronunciation_uk }}]</span>
              </div>
            </div>

            <div class="word-definition">
              <p>{{ currentWord.definition }}</p>
            </div>

            <div v-if="currentWord.examples && currentWord.examples.length" class="word-examples">
              <h3>例句</h3>
              <div v-for="example in currentWord.examples" :key="example.id" class="example-item">
                <p class="example-en">{{ example.sentence_en }}</p>
                <p class="example-cn">{{ example.sentence_cn }}</p>
              </div>
            </div>

            <div class="word-footer">
              <div class="progress-info">
                <span>进度 {{ currentIndex + 1 }} / {{ totalWords }}</span>
                <el-progress :percentage="stepPercentage" :show-text="false" />
              </div>
              <div class="word-actions">
                <el-button v-if="currentIndex > 0" round @click="previousWord">上一个</el-button>
                <el-button type="primary" round @click="nextWord">
                  {{ currentIndex < totalWords - 1 ? '下一个' : '完成' }}
                </el-button>
              </div>
            </div>
          </div>
        </el-card>

        <aside class="learn-sidebar">
          <el-card class="sidebar-card progress-card">
            <div class="side-header">
              <h3>学习总览</h3>
              <span class="side-sub">保持稳定节奏</span>
            </div>
            <div class="progress-overview">
              <el-progress type="circle" :percentage="completionPercentage" :width="120" />
              <div class="progress-meta">
                <div class="progress-item">
                  <span class="label">已掌握</span>
                  <span class="value">{{ completedCount }} 词</span>
                </div>
                <div class="progress-item">
                  <span class="label">剩余</span>
                  <span class="value">{{ remainingCount }} 词</span>
                </div>
              </div>
            </div>
          </el-card>

          <el-card class="sidebar-card tips-card">
            <div class="side-header">
              <h3>学习提示</h3>
              <span class="side-sub">提升记忆效率</span>
            </div>
            <ul class="tips-list">
              <li v-for="tip in learningTips" :key="tip">{{ tip }}</li>
            </ul>
          </el-card>
        </aside>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { learningAPI } from '@/api/learning'
import { ElMessage } from 'element-plus'
import { Timer, Reading, CircleCheck, Flag, Loading } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(true)
const words = ref([])
const currentIndex = ref(0)
const learnedWords = reactive(new Set())

const currentWord = computed(() => words.value[currentIndex.value] || null)
const totalWords = computed(() => words.value.length)
const completedCount = computed(() => Math.min(learnedWords.size, totalWords.value))
const remainingCount = computed(() => Math.max(totalWords.value - completedCount.value, 0))
const stepPercentage = computed(() => {
  if (!totalWords.value) return 0
  return Math.min(100, Math.round(((currentIndex.value + 1) / totalWords.value) * 100))
})
const completionPercentage = computed(() => {
  if (!totalWords.value) return 0
  return Math.min(100, Math.round((completedCount.value / totalWords.value) * 100))
})

const heroTitle = computed(() => {
  if (loading.value) return '正在加载今日词表'
  if (!totalWords.value) return '今日学习任务已完成'
  return `正在学习第 ${currentIndex.value + 1} 个词汇`
})

const heroSubtitle = computed(() => {
  if (loading.value) return '系统正在为你准备专属的学习词表，请稍候。'
  if (!totalWords.value) return '今日新词任务已全部完成，欢迎继续复习或挑战 PK 对战。'
  return `剩余 ${remainingCount.value} 个词汇，保持节奏持续巩固记忆。`
})

const heroStats = computed(() => [
  {
    label: '今日词汇',
    value: `${totalWords.value} 个`,
    icon: Reading,
    color: '#6366f1',
    tint: 'rgba(99, 102, 241, 0.16)'
  },
  {
    label: '已掌握',
    value: `${completedCount.value} 个`,
    icon: CircleCheck,
    color: '#22c55e',
    tint: 'rgba(34, 197, 94, 0.16)'
  },
  {
    label: '剩余任务',
    value: `${remainingCount.value} 个`,
    icon: Flag,
    color: '#f97316',
    tint: 'rgba(249, 115, 22, 0.16)'
  }
])

const learningTips = computed(() => {
  if (loading.value) {
    return ['准备一段专注时间，保持舒适坐姿迎接新词。']
  }
  if (!totalWords.value) {
    return [
      '回顾今日已掌握的词汇，尝试用它们造句。',
      '开启复习模式或前往讨论区分享学习心得。'
    ]
  }
  const word = currentWord.value
  if (!word) {
    return ['请稍候，系统正在调整当前词汇展示。']
  }
  return [
    '朗读单词与释义，借助发音巩固记忆印象。',
    `关注例句中的搭配用法，加深对「${word.word}」的语境理解。`,
    '遇到生僻词可做简单标记，稍后在复习模块重点强化。'
  ]
})

const loadTodayWords = async () => {
  loading.value = true
  try {
    const response = await learningAPI.getTodayWords()
    words.value = response.new_words || []
    currentIndex.value = 0
    learnedWords.clear()
    if (words.value.length === 0) {
      ElMessage.info('今日学习任务已完成')
    }
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const markAsLearned = async (wordId) => {
  if (learnedWords.has(wordId)) return
  try {
    await learningAPI.learnWord({ word_id: wordId })
    learnedWords.add(wordId)
  } catch (error) {
    console.error('Failed to mark word as learned:', error)
  }
}

const nextWord = async () => {
  if (currentWord.value) {
    await markAsLearned(currentWord.value.id)
  }

  if (currentIndex.value < totalWords.value - 1) {
    currentIndex.value += 1
  } else {
    ElMessage.success('今日学习任务完成！')
    router.push('/home')
  }
}

const previousWord = () => {
  if (currentIndex.value > 0) {
    currentIndex.value -= 1
  }
}

onMounted(() => {
  loadTodayWords()
})
</script>

<style scoped>
.learn-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(129, 140, 248, 0.12), rgba(59, 130, 246, 0.08));
  display: flex;
  flex-direction: column;
  gap: 36px;
}

.learn-hero {
  position: relative;
  padding: 48px 0;
  overflow: hidden;
}

.hero-layer {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.hero-layer--glow {
  background: linear-gradient(120deg, rgba(59, 130, 246, 0.22), rgba(14, 165, 233, 0.18));
}

.hero-layer--flare {
  background: radial-gradient(circle at 18% 26%, rgba(59, 130, 246, 0.28), transparent 58%);
}

.hero-body {
  position: relative;
  z-index: 1;
  width: min(100%, calc(var(--content-max-width) + 120px));
  margin: 0 auto;
  padding: 0 clamp(20px, 5vw, 40px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 48px;
}

.hero-intro {
  display: flex;
  flex-direction: column;
  gap: 18px;
  max-width: 560px;
}

.hero-eyebrow {
  letter-spacing: 2px;
  font-size: 13px;
  font-weight: 600;
  color: #1d4ed8;
  text-transform: uppercase;
}

.hero-title {
  margin: 0;
  font-size: clamp(34px, 4vw, 46px);
  color: #0f172a;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  line-height: 1.6;
}

.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hero-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.92);
  color: #1d4ed8;
  font-size: 13px;
  font-weight: 600;
  box-shadow: 0 18px 32px rgba(15, 23, 42, 0.16);
}

.hero-tag--alt {
  background: rgba(34, 197, 94, 0.12);
  color: #047857;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px 32px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(2, 132, 199, 0.18);
}

.hero-stat {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 52px;
  height: 52px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon .el-icon {
  font-size: 26px;
}

.stat-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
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

.learn-main {
  padding: 0 clamp(20px, 5vw, 40px) 56px;
}

.learn-layout {
  width: min(100%, var(--content-max-width));
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(0, 0.85fr);
  gap: 28px;
  align-items: start;
}

.learn-card,
.sidebar-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(59, 130, 246, 0.16);
}

.main-card {
  padding: 28px 32px;
  min-height: 420px;
  display: flex;
  flex-direction: column;
}

.state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: #64748b;
}

.state-icon {
  color: #2563eb;
}

.word-view {
  display: flex;
  flex-direction: column;
  gap: 24px;
  flex: 1;
}

.word-header {
  display: flex;
  flex-direction: column;
  gap: 12px;
  text-align: center;
}

.word-meta {
  display: flex;
  justify-content: center;
  gap: 12px;
  align-items: center;
  color: #64748b;
  font-size: 13px;
}

.word-title {
  margin: 0;
  font-size: clamp(32px, 6vw, 52px);
  color: #0f172a;
  font-weight: 700;
}

.word-pronunciation {
  color: #64748b;
  font-size: 15px;
}

.pronunciation-uk {
  margin-left: 14px;
}

.word-definition {
  background: rgba(248, 250, 255, 0.95);
  border-radius: 20px;
  padding: 22px 24px;
  box-shadow: inset 0 0 0 1px rgba(59, 130, 246, 0.08);
  font-size: 18px;
  color: #1f2937;
  line-height: 1.7;
}

.word-examples {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.word-examples h3 {
  margin: 0;
  font-size: 18px;
  color: #0f172a;
}

.example-item {
  background: rgba(191, 219, 254, 0.28);
  border-radius: 18px;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.example-en {
  font-size: 16px;
  color: #1f2937;
  font-weight: 600;
}

.example-cn {
  font-size: 14px;
  color: #475569;
}

.word-footer {
  margin-top: auto;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.progress-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
  color: #64748b;
}

.word-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.learn-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.sidebar-card {
  padding: 24px 28px;
  box-shadow: 0 24px 44px rgba(14, 165, 233, 0.16);
}

.side-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.side-header h3 {
  margin: 0;
  font-size: 18px;
  color: #0f172a;
}

.side-sub {
  font-size: 13px;
  color: #94a3b8;
}

.progress-overview {
  margin-top: 18px;
  display: flex;
  gap: 18px;
  align-items: center;
}

.progress-meta {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.progress-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: #475569;
}

.progress-item .label {
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.progress-item .value {
  font-size: 18px;
  font-weight: 600;
  color: #0f172a;
}

.tips-list {
  margin: 18px 0 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #475569;
  font-size: 14px;
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .learn-layout {
    grid-template-columns: 1fr;
  }

  .learn-sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .sidebar-card {
    flex: 1 1 280px;
  }
}

@media (max-width: 768px) {
  .learn-hero {
    padding: 38px 0;
  }

  .main-card {
    padding: 24px;
  }

  .word-actions {
    flex-direction: column;
  }

  .progress-overview {
    flex-direction: column;
    align-items: flex-start;
  }
}

@media (max-width: 560px) {
  .learn-sidebar {
    flex-direction: column;
  }

  .hero-tag {
    width: 100%;
    justify-content: center;
  }

  .word-definition {
    padding: 18px;
  }

  .example-item {
    padding: 14px;
  }
}
</style>

