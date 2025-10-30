<template>
  <div class="home-page">
    <section class="home-hero">
      <div class="hero-layer hero-layer--primary"></div>
      <div class="hero-layer hero-layer--accent"></div>
      <div class="hero-content">
        <div class="hero-copy">
          <p class="hero-eyebrow">EngLearn · 智能英语学习</p>
          <h1 class="hero-title">{{ heroGreeting }}</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>

          <div class="hero-actions">
            <el-button type="primary" size="large" round @click="goToLearn">
              立即开始学习
            </el-button>
            <el-button size="large" round plain @click="goToReview">
              查看复习计划
            </el-button>
          </div>

          <div class="hero-insights">
            <div
              v-for="insight in heroInsights"
              :key="insight.label"
              class="hero-insight"
            >
              <span class="insight-value">{{ insight.value }}</span>
              <span class="insight-label">{{ insight.label }}</span>
            </div>
          </div>
        </div>

        <div class="hero-visual">
          <div class="visual-card">
            <div class="visual-header">
              <span>今日进度</span>
              <el-tag size="large" effect="dark">{{ progressPercentage }}%</el-tag>
            </div>
            <el-progress
              :percentage="progressPercentage"
              :color="progressColor"
              :stroke-width="12"
              :show-text="false"
            />
            <div class="visual-details">
              <p>今日新词 {{ stats.today_learned }} / {{ stats.daily_target }}</p>
              <p>待复习 {{ stats.pending_review }} 个 · 已掌握 {{ stats.total_mastered }} 个</p>
            </div>
            <div class="visual-pills">
              <span class="pill">连续 {{ stats.continuous_days }} 天</span>
              <span class="pill">累计 {{ stats.total_words_learned }} 词</span>
            </div>
          </div>
          <div class="floating-bubbles">
            <span class="bubble bubble--a"></span>
            <span class="bubble bubble--b"></span>
            <span class="bubble bubble--c"></span>
          </div>
        </div>
      </div>
    </section>

    <main class="home-content">
      <section class="panel stat-panel">
        <div class="panel-header">
          <h2>学习总览</h2>
          <span class="panel-sub">掌握学习节奏，持续成长</span>
        </div>
        <div class="stat-grid">
          <el-card
            v-for="card in statCards"
            :key="card.label"
            class="stat-card"
          >
            <div class="stat-card__icon" :style="{ background: card.tint }">
              <el-icon :style="{ color: card.color }">
                <component :is="card.icon" />
              </el-icon>
            </div>
            <div class="stat-card__meta">
              <span class="stat-card__value">{{ card.value }}</span>
              <span class="stat-card__label">{{ card.label }}</span>
            </div>
          </el-card>
        </div>
      </section>

      <section class="panel tasks-panel">
        <div class="panel-header">
          <h2>今日任务</h2>
          <span class="panel-sub">围绕目标安排好学习和复习节奏</span>
        </div>
        <div class="tasks-grid">
          <el-card class="task-card primary">
            <template #header>
              <div class="task-header">
                <div>
                  <h3>新词计划</h3>
                  <p>完成今日目标，持续拓展词汇量</p>
                </div>
                <el-button type="primary" size="small" round @click="goToLearn">
                  去学习
                </el-button>
              </div>
            </template>
            <div class="task-body">
              <div class="task-progress">
                <span>{{ stats.today_learned }} / {{ stats.daily_target }} 个</span>
                <el-progress
                  :percentage="progressPercentage"
                  :color="progressColor"
                  :stroke-width="10"
                  :show-text="false"
                />
              </div>
              <ul class="task-tips">
                <li>精选 {{ stats.daily_target }} 个核心词汇</li>
                <li>同步记录例句与发音，加深印象</li>
              </ul>
            </div>
          </el-card>

          <el-card class="task-card success">
            <template #header>
              <div class="task-header">
                <div>
                  <h3>复习进度</h3>
                  <p>按遗忘曲线及时巩固记忆</p>
                </div>
                <el-button type="success" size="small" round @click="goToReview">
                  去复习
                </el-button>
              </div>
            </template>
            <div class="task-body">
              <div class="review-stats">
                <div class="review-item">
                  <span class="review-value">{{ stats.pending_review }}</span>
                  <span class="review-label">今日待复习</span>
                </div>
                <div class="review-item">
                  <span class="review-value">{{ stats.total_reviewing }}</span>
                  <span class="review-label">复习中</span>
                </div>
                <div class="review-item">
                  <span class="review-value">{{ stats.total_mastered }}</span>
                  <span class="review-label">已掌握</span>
                </div>
              </div>
              <p class="task-note">复习建议：把握碎片时间，复习更高效。</p>
            </div>
          </el-card>
        </div>
      </section>

      <section class="panel shortcuts-panel">
        <div class="panel-header">
          <h2>快捷功能</h2>
          <span class="panel-sub">站内核心功能，一键直达</span>
        </div>
        <div class="shortcut-grid">
          <div
            v-for="shortcut in shortcuts"
            :key="shortcut.path"
            class="shortcut-card"
            :style="{ background: shortcut.background }"
            @click="router.push(shortcut.path)"
          >
            <div class="shortcut-icon">
              <el-icon :style="{ color: shortcut.color }">
                <component :is="shortcut.icon" />
              </el-icon>
            </div>
            <div class="shortcut-meta">
              <h3>{{ shortcut.label }}</h3>
              <p>{{ shortcut.description }}</p>
            </div>
            <el-icon class="shortcut-arrow"><ArrowRight /></el-icon>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { learningAPI } from '@/api/learning'
import {
  Collection,
  Calendar,
  Clock,
  Trophy,
  ChatDotRound,
  Search as SearchIcon,
  Reading,
  Medal,
  DataAnalysis,
  ArrowRight
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const stats = reactive({
  total_words_learned: 0,
  continuous_days: 0,
  pending_review: 0,
  today_learned: 0,
  daily_target: 20,
  total_reviewing: 0,
  total_mastered: 0
})

const heroGreeting = computed(() => `你好，${userStore.user?.nickname || userStore.user?.username || '学习者'}`)

const heroSubtitle = computed(() => {
  if (!stats.continuous_days) {
    return '从今天开始积累，一点点进步就能看见差距。'
  }
  return `你已经连续学习 ${stats.continuous_days} 天，继续保持热情吧！`
})

const heroInsights = computed(() => [
  {
    label: '今日新词',
    value: `${stats.today_learned} / ${stats.daily_target}`
  },
  {
    label: '待复习',
    value: `${stats.pending_review} 个`
  },
  {
    label: 'PK 胜利',
    value: `${userStore.user?.total_pk_wins || 0} 场`
  }
])

const statCards = computed(() => [
  {
    label: '累计掌握单词',
    value: stats.total_words_learned,
    icon: Collection,
    color: '#2563eb',
    tint: 'rgba(37, 99, 235, 0.12)'
  },
  {
    label: '连续打卡',
    value: `${stats.continuous_days} 天`,
    icon: Calendar,
    color: '#10b981',
    tint: 'rgba(16, 185, 129, 0.12)'
  },
  {
    label: '待复习',
    value: `${stats.pending_review} 个`,
    icon: Clock,
    color: '#f59e0b',
    tint: 'rgba(245, 158, 11, 0.12)'
  },
  {
    label: 'PK 胜场',
    value: userStore.user?.total_pk_wins || 0,
    icon: Trophy,
    color: '#ec4899',
    tint: 'rgba(236, 72, 153, 0.12)'
  }
])

const shortcuts = [
  {
    label: 'PK 对战',
    description: '实时匹配，与好友 PK 英语实力',
    icon: Trophy,
    color: '#2563eb',
    background: 'linear-gradient(135deg, rgba(37, 99, 235, 0.12), rgba(59, 130, 246, 0.08))',
    path: '/pk'
  },
  {
    label: '每日打卡',
    description: '养成习惯，记录每一点进步',
    icon: Calendar,
    color: '#059669',
    background: 'linear-gradient(135deg, rgba(5, 150, 105, 0.12), rgba(16, 185, 129, 0.08))',
    path: '/checkin'
  },
  {
    label: '讨论区',
    description: '和学习伙伴交流方法与心得',
    icon: ChatDotRound,
    color: '#f97316',
    background: 'linear-gradient(135deg, rgba(249, 115, 22, 0.12), rgba(251, 191, 36, 0.1))',
    path: '/forum'
  },
  {
    label: '单词速查',
    description: '随时随地，快速检索词汇',
    icon: SearchIcon,
    color: '#ec4899',
    background: 'linear-gradient(135deg, rgba(236, 72, 153, 0.12), rgba(244, 114, 182, 0.1))',
    path: '/search'
  }
]

const progressPercentage = computed(() => {
  if (!stats.daily_target) return 0
  const value = Math.round((stats.today_learned / stats.daily_target) * 100)
  return Math.min(100, Math.max(0, value))
})

const progressColor = computed(() => {
  const percentage = progressPercentage.value
  if (percentage < 50) return '#F56C6C'
  if (percentage < 100) return '#E6A23C'
  return '#67C23A'
})

const loadStats = async () => {
  try {
    const response = await learningAPI.getLearningStats()
    Object.assign(stats, response)
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

const goToLearn = () => {
  router.push('/learn')
}

const goToReview = () => {
  router.push('/review')
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
.home-page {
  background: radial-gradient(circle at top right, rgba(118, 75, 162, 0.08), rgba(102, 126, 234, 0.04));
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.home-hero {
  position: relative;
  overflow: hidden;
  min-height: 320px;
  padding: 48px 0 32px;
}

.hero-layer {
  position: absolute;
  inset: 0;
  opacity: 0.8;
}

.hero-layer--primary {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.12), rgba(118, 75, 162, 0.18));
}

.hero-layer--accent {
  background: radial-gradient(circle at 20% 20%, rgba(59, 130, 246, 0.25), transparent 55%);
}

.hero-content {
  position: relative;
  z-index: 1;
  width: min(100%, calc(var(--content-max-width) + 120px));
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr);
  gap: 48px;
  padding: 0 clamp(20px, 5vw, 40px);
  align-items: center;
}

.hero-copy {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.hero-eyebrow {
  font-size: 14px;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: #6366f1;
  font-weight: 600;
}

.hero-title {
  font-size: clamp(32px, 4.4vw, 44px);
  line-height: 1.2;
  color: #0f172a;
  margin: 0;
}

.hero-subtitle {
  font-size: 16px;
  color: #475569;
  max-width: 520px;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
}

.hero-insights {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
  margin-top: 8px;
}

.hero-insight {
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 18px 38px rgba(15, 23, 42, 0.08);
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.insight-value {
  font-size: 20px;
  font-weight: 600;
  color: #1d4ed8;
}

.insight-label {
  font-size: 13px;
  color: #64748b;
}

.hero-visual {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.visual-card {
  position: relative;
  z-index: 2;
  width: min(100%, 360px);
  padding: 24px 22px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.2);
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.visual-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
  color: #334155;
}

.visual-details {
  display: flex;
  flex-direction: column;
  gap: 6px;
  color: #475569;
  font-size: 14px;
}

.visual-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pill {
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(99, 102, 241, 0.1);
  color: #4338ca;
  font-size: 13px;
}

.floating-bubbles {
  position: absolute;
  inset: 0;
  display: flex;
  justify-content: center;
  align-items: center;
  pointer-events: none;
}

.bubble {
  position: absolute;
  border-radius: 999px;
  opacity: 0.6;
  filter: blur(0.5px);
  animation: float 6s ease-in-out infinite;
}

.bubble--a {
  width: 220px;
  height: 220px;
  background: rgba(59, 130, 246, 0.22);
  top: 30%;
  left: 10%;
  animation-delay: 0.3s;
}

.bubble--b {
  width: 160px;
  height: 160px;
  background: rgba(236, 72, 153, 0.2);
  bottom: 12%;
  right: 12%;
  animation-delay: 0.8s;
}

.bubble--c {
  width: 120px;
  height: 120px;
  background: rgba(16, 185, 129, 0.18);
  top: 12%;
  right: 24%;
  animation-delay: 1.1s;
}

.home-content {
  width: min(100%, var(--content-max-width));
  margin: 0 auto 48px;
  padding: 0 clamp(20px, 5vw, 40px);
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.panel {
  background: rgba(255, 255, 255, 0.92);
  border-radius: 26px;
  box-shadow: 0 22px 45px rgba(102, 126, 234, 0.12);
  padding: 28px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.panel-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.panel-header h2 {
  margin: 0;
  font-size: 22px;
  color: #0f172a;
}

.panel-sub {
  font-size: 14px;
  color: #64748b;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  display: flex;
  gap: 16px;
  border-radius: 20px;
  padding: 20px;
  align-items: center;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 20px 40px rgba(59, 130, 246, 0.16);
}

.stat-card__icon {
  width: 52px;
  height: 52px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-card__icon .el-icon {
  font-size: 26px;
}

.stat-card__meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.stat-card__value {
  font-size: 22px;
  font-weight: 600;
  color: #0f172a;
}

.stat-card__label {
  font-size: 14px;
  color: #64748b;
}

.tasks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
}

.task-card {
  border-radius: 24px;
  overflow: hidden;
}

.task-card.primary :deep(.el-card__header) {
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.6), rgba(79, 70, 229, 0.4));
  color: #fff;
}

.task-card.success :deep(.el-card__header) {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.6), rgba(59, 130, 246, 0.4));
  color: #fff;
}

.task-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.task-header h3 {
  margin: 0 0 6px;
  font-size: 18px;
}

.task-header p {
  margin: 0;
  font-size: 13px;
  opacity: 0.85;
}

.task-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.task-progress {
  display: flex;
  flex-direction: column;
  gap: 10px;
  font-weight: 600;
  color: #1e293b;
}

.task-tips {
  margin: 0;
  padding-left: 18px;
  color: #475569;
  font-size: 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.review-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.review-item {
  background: rgba(255, 255, 255, 0.85);
  border-radius: 16px;
  padding: 14px 12px;
  text-align: center;
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08);
}

.review-value {
  font-size: 18px;
  font-weight: 600;
  color: #0f172a;
}

.review-label {
  display: block;
  margin-top: 4px;
  color: #64748b;
  font-size: 13px;
}

.task-note {
  margin: 0;
  font-size: 14px;
  color: #475569;
}

.shortcut-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
}

.shortcut-card {
  position: relative;
  border-radius: 22px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  cursor: pointer;
  transition: transform 0.25s ease, box-shadow 0.25s ease;
  box-shadow: 0 20px 38px rgba(15, 23, 42, 0.08);
}

.shortcut-card:hover {
  transform: translateY(-4px) scale(1.01);
  box-shadow: 0 26px 52px rgba(59, 130, 246, 0.18);
}

.shortcut-card h3 {
  margin: 0;
  font-size: 18px;
  color: #0f172a;
}

.shortcut-card p {
  margin: 0;
  font-size: 14px;
  color: #475569;
}

.shortcut-icon {
  width: 48px;
  height: 48px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
}

.shortcut-icon .el-icon {
  font-size: 24px;
}

.shortcut-arrow {
  position: absolute;
  right: 22px;
  bottom: 20px;
  font-size: 20px;
  color: rgba(15, 23, 42, 0.4);
}

@keyframes float {
  0%, 100% {
    transform: translate3d(0, 0, 0);
  }
  50% {
    transform: translate3d(0, -12px, 0);
  }
}

@media (max-width: 1024px) {
  .hero-content {
    grid-template-columns: 1fr;
  }

  .hero-visual {
    order: -1;
  }

  .home-content {
    margin-bottom: 32px;
  }
}

@media (max-width: 768px) {
  .home-hero {
    padding: 36px 0 24px;
  }

  .hero-actions {
    gap: 10px;
  }

  .hero-insights {
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  }

  .panel {
    padding: 22px;
    border-radius: 22px;
  }

  .stat-grid {
    gap: 16px;
  }

  .tasks-grid {
    gap: 18px;
  }

  .shortcut-grid {
    gap: 16px;
  }
}

@media (max-width: 480px) {
  .hero-title {
    font-size: clamp(28px, 11vw, 32px);
  }

  .hero-subtitle {
    font-size: 15px;
  }

  .visual-card {
    padding: 20px 18px;
  }

  .panel {
    padding: 20px;
  }

  .stat-card {
    padding: 16px;
  }

  .shortcut-card {
    padding: 20px;
  }
}
</style>

