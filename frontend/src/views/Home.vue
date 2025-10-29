<template>
  <div class="home-container">
    <!-- 导航栏 -->
    <el-header class="header">
      <div class="header-content">
        <h1 class="logo">EngLearn</h1>
        <el-menu
          mode="horizontal"
          :default-active="activeMenu"
          :router="true"
          class="menu"
        >
          <el-menu-item index="/home">首页</el-menu-item>
          <el-menu-item index="/learn">学习</el-menu-item>
          <el-menu-item index="/review">复习</el-menu-item>
          <el-menu-item index="/checkin">打卡</el-menu-item>
          <el-menu-item index="/pk">PK对战</el-menu-item>
          <el-menu-item index="/forum">讨论区</el-menu-item>
          <el-menu-item index="/search">速查</el-menu-item>
        </el-menu>
        <el-dropdown @command="handleCommand">
          <span class="user-info">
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
    </el-header>

    <!-- 主要内容 -->
    <div class="main-content">
      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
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
        <el-col :span="6">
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
        <el-col :span="6">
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
        <el-col :span="6">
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
        <el-col :span="12">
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
                :percentage="Math.round((stats.today_learned / stats.daily_target) * 100)"
                :color="progressColor"
              />
            </div>
          </el-card>
        </el-col>
        <el-col :span="12">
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
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '@/store/user'
import { learningAPI } from '@/api/learning'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const stats = reactive({
  total_words_learned: 0,
  continuous_days: 0,
  pending_review: 0,
  today_learned: 0,
  daily_target: 20,
  total_reviewing: 0,
  total_mastered: 0
})

const progressColor = computed(() => {
  const percentage = (stats.today_learned / stats.daily_target) * 100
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
  if (command === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } else if (command === 'profile') {
    router.push('/profile')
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
.home-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  padding: 0;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 20px;
}

.logo {
  font-size: 24px;
  color: #667eea;
  margin: 0;
}

.menu {
  flex: 1;
  margin: 0 40px;
  border: none;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.username {
  color: #333;
}

.main-content {
  max-width: 1200px;
  margin: 20px auto;
  padding: 0 20px;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 40px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.task-row {
  margin-bottom: 20px;
}

.task-card {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.task-content {
  padding: 10px 0;
}

.task-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  color: #666;
}

.function-card {
  margin-bottom: 20px;
}

.functions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.function-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  background: #f9f9f9;
}

.function-item:hover {
  background: #f0f0f0;
  transform: translateY(-3px);
}

.function-item span {
  font-size: 14px;
  color: #333;
}
</style>

