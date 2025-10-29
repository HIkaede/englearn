<template>
  <div class="home-container">
    <!-- 导航栏 -->
    <el-header class="header">
      <div class="header-content">
        <div class="brand">
          <h1 class="logo">EngLearn</h1>
          <el-button
            v-if="isMobile"
            class="menu-toggle"
            circle
            type="primary"
            link
            @click="mobileMenuVisible = true"
          >
            <el-icon><Menu /></el-icon>
          </el-button>
        </div>
        <el-menu
          v-if="!isMobile"
          mode="horizontal"
          :default-active="activeMenu"
          :router="true"
          class="menu"
          @select="onMenuSelect"
        >
          <el-menu-item index="/home">首页</el-menu-item>
          <el-menu-item index="/learn">学习</el-menu-item>
          <el-menu-item index="/review">复习</el-menu-item>
          <el-menu-item index="/checkin">打卡</el-menu-item>
          <el-menu-item index="/pk">PK对战</el-menu-item>
          <el-menu-item index="/forum">讨论区</el-menu-item>
          <el-menu-item index="/search">速查</el-menu-item>
        </el-menu>
        <div class="header-right">
          <el-dropdown class="user-dropdown" @command="handleCommand">
            <span class="user-info" :class="{ 'is-mobile': isMobile }">
              <el-avatar :src="userStore.user?.avatar" size="small">
                {{ userStore.user?.nickname?.[0] || 'U' }}
              </el-avatar>
              <span class="username">{{ userStore.user?.nickname || userStore.user?.username }}</span>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>

    <el-drawer
      v-model="mobileMenuVisible"
      direction="rtl"
      size="75%"
      :with-header="false"
      class="mobile-menu"
    >
      <div class="mobile-menu-body">
        <div class="mobile-user">
          <el-avatar :src="userStore.user?.avatar" size="large">
            {{ userStore.user?.nickname?.[0] || 'U' }}
          </el-avatar>
          <div class="mobile-user-meta">
            <span class="mobile-username">{{ userStore.user?.nickname || userStore.user?.username }}</span>
            <span class="mobile-sub">欢迎回来</span>
          </div>
          <div class="mobile-actions">
            <el-button type="primary" link @click="handleCommand('profile')">个人中心</el-button>
            <el-button type="danger" link @click="handleCommand('logout')">退出登录</el-button>
          </div>
        </div>
        <el-menu
          mode="vertical"
          :default-active="activeMenu"
          :router="true"
          class="mobile-menu-list"
          @select="onMenuSelect"
        >
          <el-menu-item index="/home">首页</el-menu-item>
          <el-menu-item index="/learn">学习</el-menu-item>
          <el-menu-item index="/review">复习</el-menu-item>
          <el-menu-item index="/checkin">打卡</el-menu-item>
          <el-menu-item index="/pk">PK对战</el-menu-item>
          <el-menu-item index="/forum">讨论区</el-menu-item>
          <el-menu-item index="/search">速查</el-menu-item>
        </el-menu>
      </div>
    </el-drawer>

    <!-- 主要内容 -->
    <div class="main-content">
      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#409EFF"><Collection /></el-icon>
              <div>
                <div class="stat-value">{{ stats.total_words_learned }}</div>
                <div class="stat-label">已学单词</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#67C23A"><Calendar /></el-icon>
              <div>
                <div class="stat-value">{{ stats.continuous_days }}</div>
                <div class="stat-label">连续打卡</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#E6A23C"><Clock /></el-icon>
              <div>
                <div class="stat-value">{{ stats.pending_review }}</div>
                <div class="stat-label">待复习</div>
              </div>
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card class="stat-card">
            <div class="stat-content">
              <el-icon class="stat-icon" color="#F56C6C"><Trophy /></el-icon>
              <div>
                <div class="stat-value">{{ userStore.user?.total_pk_wins || 0 }}</div>
                <div class="stat-label">PK胜利</div>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 今日任务 -->
      <el-row :gutter="20" class="task-row">
        <el-col :xs="24" :md="12">
          <el-card class="task-card">
            <template #header>
              <div class="card-header">
                <span>今日新词</span>
                <el-button type="primary" size="small" @click="goToLearn">开始学习</el-button>
              </div>
            </template>
            <div class="task-content">
              <div class="task-info">
                <span>今日目标：{{ stats.daily_target }} 个</span>
                <span>已完成：{{ stats.today_learned }} 个</span>
              </div>
              <el-progress
                :percentage="progressPercentage"
                :color="progressColor"
              />
            </div>
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card class="task-card">
            <template #header>
              <div class="card-header">
                <span>复习计划</span>
                <el-button type="success" size="small" @click="goToReview">去复习</el-button>
              </div>
            </template>
            <div class="task-content">
              <div class="task-info">
                <span>今日待复习：{{ stats.pending_review }} 个</span>
                <span>复习中：{{ stats.total_reviewing }} 个</span>
              </div>
              <div class="task-info">
                <span>已掌握：{{ stats.total_mastered }} 个</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>

      <!-- 快捷功能 -->
      <el-card class="function-card">
        <template #header>
          <span>快捷功能</span>
        </template>
        <div class="functions">
          <div class="function-item" @click="$router.push('/pk')">
            <el-icon size="40" color="#409EFF"><Trophy /></el-icon>
            <span>PK对战</span>
          </div>
          <div class="function-item" @click="$router.push('/checkin')">
            <el-icon size="40" color="#67C23A"><Calendar /></el-icon>
            <span>每日打卡</span>
          </div>
          <div class="function-item" @click="$router.push('/forum')">
            <el-icon size="40" color="#E6A23C"><ChatDotRound /></el-icon>
            <span>讨论区</span>
          </div>
          <div class="function-item" @click="$router.push('/search')">
            <el-icon size="40" color="#F56C6C"><Search /></el-icon>
            <span>单词速查</span>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/store/user'
import { learningAPI } from '@/api/learning'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const isMobile = ref(false)
const mobileMenuVisible = ref(false)

const stats = reactive({
  total_words_learned: 0,
  continuous_days: 0,
  pending_review: 0,
  today_learned: 0,
  daily_target: 20,
  total_reviewing: 0,
  total_mastered: 0
})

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

const handleCommand = (command) => {
  mobileMenuVisible.value = false
  if (command === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } else if (command === 'profile') {
    router.push('/profile')
  }
}

const onMenuSelect = () => {
  if (isMobile.value) {
    mobileMenuVisible.value = false
  }
}

const updateIsMobile = () => {
  isMobile.value = window.innerWidth <= 768
}

const goToLearn = () => {
  router.push('/learn')
}

const goToReview = () => {
  router.push('/review')
}

onMounted(() => {
  loadStats()
  updateIsMobile()
  window.addEventListener('resize', updateIsMobile)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateIsMobile)
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background: linear-gradient(140deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.08));
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  box-shadow: 0 12px 32px rgba(102, 126, 234, 0.08);
  border-bottom: 1px solid rgba(102, 126, 234, 0.08);
  padding: 0;
}

.header-content {
  width: min(100%, var(--content-max-width));
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  height: 72px;
  padding: 0 32px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo {
  font-size: 26px;
  color: var(--brand-primary);
  margin: 0;
  letter-spacing: 1px;
}

.menu-toggle {
  border: none;
  color: var(--brand-primary);
  width: 40px;
  height: 40px;
}

.menu {
  flex: 1;
  border: none;
  background: transparent;
  min-width: 0;
}

.header-right {
  display: flex;
  align-items: center;
  justify-content: flex-end;
}

.user-dropdown {
  display: inline-flex;
}

.user-info {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 999px;
  transition: background var(--transition-base);
}

.user-info:hover {
  background: rgba(102, 126, 234, 0.08);
}

.user-info.is-mobile .username {
  display: none;
}

.username {
  color: #334155;
  font-weight: 500;
}

.main-content {
  width: min(100%, var(--content-max-width));
  margin: 24px auto 48px;
  padding: 0 32px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.stats-row,
.task-row {
  margin: 0;
}

.stats-row :deep(.el-col),
.task-row :deep(.el-col) {
  margin-bottom: 16px;
}

.stat-card,
.task-card,
.function-card {
  border-radius: var(--card-radius);
  overflow: hidden;
}

.stat-card {
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base);
}

.stat-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 20px 40px rgba(102, 126, 234, 0.15);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  font-size: 40px;
}

.stat-value {
  font-size: 30px;
  font-weight: 700;
  color: #1f2933;
}

.stat-label {
  color: #64748b;
  font-size: 14px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.task-content {
  padding: 16px 0;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.task-info {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px 16px;
  color: #475569;
}

.functions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 20px;
}

.function-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 24px;
  border-radius: 18px;
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base);
  background: linear-gradient(160deg, rgba(102, 126, 234, 0.12), rgba(118, 75, 162, 0.12));
  backdrop-filter: blur(4px);
}

.function-item:hover {
  transform: translateY(-4px) scale(1.01);
  box-shadow: 0 18px 36px rgba(118, 75, 162, 0.12);
}

.function-item span {
  font-size: 15px;
  color: #334155;
  font-weight: 500;
}

.mobile-menu :deep(.el-drawer__body) {
  padding: 0;
}

.mobile-menu-body {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 24px;
  height: 100%;
}

.mobile-user {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(102, 126, 234, 0.1);
}

.mobile-user-meta {
  text-align: center;
}

.mobile-username {
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.mobile-sub {
  font-size: 13px;
  color: #94a3b8;
}

.mobile-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: center;
}

.mobile-menu-list {
  border-right: none;
}

@media (max-width: 1024px) {
  .header-content {
    padding: 0 20px;
    height: 64px;
  }

  .menu {
    margin-left: auto;
  }

  .main-content {
    padding: 0 20px;
  }
}

@media (min-width: 1025px) {
  .stats-row :deep(.el-col),
  .task-row :deep(.el-col) {
    margin-bottom: 0;
  }
}

@media (max-width: 768px) {
  .header-content {
    gap: 16px;
  }

  .logo {
    font-size: 22px;
  }

  .main-content {
    padding: 0 18px;
    gap: 28px;
  }

  .stat-content {
    gap: 14px;
  }

  .stat-value {
    font-size: 26px;
  }

  .task-content {
    gap: 18px;
  }

  .task-info {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .function-item {
    padding: 20px;
  }
}

@media (max-width: 480px) {
  .header-content {
    padding: 0 16px;
  }

  .logo {
    font-size: 20px;
  }

  .main-content {
    padding: 0 16px;
    gap: 28px;
  }

  .function-item {
    padding: 16px;
  }
}
</style>

