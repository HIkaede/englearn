<template>
  <header class="app-navbar" :class="{ 'is-scrolled': isScrolled }">
    <div class="navbar-inner">
      <div class="brand">
        <router-link to="/home" class="logo">EngLearn</router-link>
        <el-button
          v-if="isMobile"
          class="hamburger"
          circle
          link
          @click="toggleDrawer(true)"
        >
          <el-icon><Menu /></el-icon>
        </el-button>
      </div>

      <nav class="nav-links" v-if="!isMobile">
        <el-menu
          mode="horizontal"
          :default-active="activePath"
          :router="true"
          :ellipsis="false"
          class="nav-menu"
        >
          <el-menu-item
            v-for="item in menuItems"
            :key="item.path"
            :index="item.path"
            class="nav-item"
          >
            <el-icon v-if="item.icon" class="nav-icon"><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </el-menu-item>
        </el-menu>
      </nav>

      <div class="nav-actions">
        <el-input
          v-if="!isMobile"
          v-model="quickSearch"
          placeholder="搜索词汇或内容"
          size="small"
          class="search-input"
          @keyup.enter="handleQuickSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-dropdown trigger="click" @command="handleCommand">
          <span class="user-chip">
            <el-avatar :src="userStore.user?.avatar" size="small">
              {{ userInitial }}
            </el-avatar>
            <span class="user-name">{{ displayName }}</span>
            <el-icon class="chevron"><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <el-icon><User /></el-icon>
                <span>个人中心</span>
              </el-dropdown-item>
              <el-dropdown-item command="checkin">
                <el-icon><Calendar /></el-icon>
                <span>今日打卡</span>
              </el-dropdown-item>
              <el-dropdown-item command="logout" divided>
                <el-icon><SwitchButton /></el-icon>
                <span>退出登录</span>
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>

    <el-drawer
      v-model="drawerVisible"
      direction="rtl"
      size="78%"
      :with-header="false"
      class="nav-drawer"
    >
      <div class="drawer-body">
        <div class="drawer-header">
          <div class="drawer-profile">
            <el-avatar :src="userStore.user?.avatar" size="large">
              {{ userInitial }}
            </el-avatar>
            <div class="drawer-meta">
              <p class="drawer-name">{{ displayName }}</p>
              <p class="drawer-sub">欢迎回来，继续学习吧！</p>
            </div>
          </div>
          <el-button circle link class="drawer-close" @click="toggleDrawer(false)">
            <el-icon><Close /></el-icon>
          </el-button>
        </div>

        <el-input
          v-model="quickSearch"
          placeholder="搜索词汇或内容"
          size="large"
          class="drawer-search"
          @keyup.enter="handleQuickSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-menu
          mode="vertical"
          :default-active="activePath"
          :router="true"
          class="drawer-menu"
          @select="toggleDrawer(false)"
        >
          <el-menu-item
            v-for="item in menuItems"
            :key="item.path"
            :index="item.path"
          >
            <el-icon class="drawer-icon" v-if="item.icon"><component :is="item.icon" /></el-icon>
            <span>{{ item.label }}</span>
          </el-menu-item>
        </el-menu>

        <div class="drawer-actions">
          <el-button size="large" type="primary" @click="goToCheckin">今日打卡</el-button>
          <el-button size="large" plain @click="handleLogout">退出登录</el-button>
        </div>
      </div>
    </el-drawer>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import {
  House,
  Reading,
  Notebook,
  Trophy,
  ChatLineRound,
  DataLine,
  Search as SearchIcon,
  Calendar,
  User,
  SwitchButton,
  ArrowDown,
  Menu,
  Close
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isMobile = ref(false)
const drawerVisible = ref(false)
const isScrolled = ref(false)
const quickSearch = ref('')

const menuItems = [
  { label: '首页', path: '/home', icon: House },
  { label: '学习', path: '/learn', icon: Reading },
  { label: '复习', path: '/review', icon: Notebook },
  { label: '打卡', path: '/checkin', icon: Calendar },
  { label: 'PK对战', path: '/pk', icon: Trophy },
  { label: '讨论区', path: '/forum', icon: ChatLineRound },
  { label: '数据速查', path: '/search', icon: DataLine }
]

const activePath = computed(() => route.meta?.activePath || route.path)

const displayName = computed(() => userStore.user?.nickname || userStore.user?.username || '用户')

const userInitial = computed(() => displayName.value?.charAt(0)?.toUpperCase() || 'U')

const updateIsMobile = () => {
  isMobile.value = window.innerWidth <= 900
}

const toggleDrawer = (value) => {
  drawerVisible.value = value
}

const handleCommand = (command) => {
  if (command === 'logout') {
    handleLogout()
  } else if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'checkin') {
    router.push('/checkin')
  }
}

const handleLogout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
  toggleDrawer(false)
}

const goToCheckin = () => {
  router.push('/checkin')
}

const handleQuickSearch = () => {
  if (!quickSearch.value.trim()) return
  router.push({ path: '/search', query: { q: quickSearch.value.trim() } })
  quickSearch.value = ''
  toggleDrawer(false)
}

const handleScroll = () => {
  isScrolled.value = window.scrollY > 8
}

onMounted(() => {
  updateIsMobile()
  handleScroll()
  window.addEventListener('resize', updateIsMobile)
  window.addEventListener('scroll', handleScroll)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateIsMobile)
  window.removeEventListener('scroll', handleScroll)
})
</script>

<style scoped>
.app-navbar {
  position: sticky;
  top: 0;
  z-index: 99;
  width: 100%;
  backdrop-filter: blur(12px);
  background: rgba(255, 255, 255, 0.85);
  transition: box-shadow 0.3s ease, background 0.3s ease;
  border-bottom: 1px solid rgba(102, 126, 234, 0.1);
}

.app-navbar.is-scrolled {
  box-shadow: 0 18px 35px rgba(102, 126, 234, 0.12);
  background: rgba(255, 255, 255, 0.95);
}

.navbar-inner {
  width: min(100%, var(--content-max-width));
  margin: 0 auto;
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 24px;
  padding: 12px clamp(16px, 4vw, 32px);
}

.brand {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo {
  text-decoration: none;
  font-size: 26px;
  font-weight: 700;
  color: var(--brand-primary);
  letter-spacing: 0.8px;
}

.hamburger {
  color: var(--brand-primary);
}

.nav-links {
  justify-self: center;
  width: 100%;
}

.nav-menu {
  border: none;
  background: transparent;
  display: flex;
  justify-content: center;
  gap: 6px;
}

.nav-item {
  border-radius: 999px !important;
  padding: 0 18px !important;
  height: 42px !important;
  line-height: 42px !important;
  margin: 0 !important;
}

.nav-item.is-active {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.25), rgba(118, 75, 162, 0.25));
  color: var(--brand-primary);
}

.nav-icon {
  margin-right: 6px;
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-input {
  width: 200px;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 999px;
  background: rgba(102, 126, 234, 0.12);
  transition: background 0.2s ease;
}

.user-chip:hover {
  background: rgba(118, 75, 162, 0.14);
}

.user-name {
  font-weight: 600;
  color: #334155;
}

.chevron {
  font-size: 12px;
  color: #94a3b8;
}

.nav-drawer :deep(.el-drawer__body) {
  padding: 0;
}

.drawer-body {
  display: flex;
  flex-direction: column;
  gap: 24px;
  padding: 24px;
  min-height: 100%;
}

.drawer-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.drawer-profile {
  display: flex;
  align-items: center;
  gap: 14px;
}

.drawer-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.drawer-name {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
}

.drawer-sub {
  margin: 0;
  color: #64748b;
  font-size: 13px;
}

.drawer-close {
  color: #475569;
}

.drawer-search {
  width: 100%;
}

.drawer-menu {
  border-right: none;
}

.drawer-menu :deep(.el-menu-item) {
  height: 48px;
  line-height: 48px;
  border-radius: 12px;
  margin-bottom: 6px;
}

.drawer-icon {
  margin-right: 10px;
}

.drawer-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: auto;
}

@media (max-width: 1024px) {
  .navbar-inner {
    gap: 18px;
    grid-template-columns: auto auto;
    justify-content: space-between;
  }

  .nav-links {
    display: none;
  }

  .nav-actions {
    justify-self: flex-end;
  }
}

@media (max-width: 768px) {
  .navbar-inner {
    grid-template-columns: auto auto;
    padding: 10px 18px;
  }

  .logo {
    font-size: 24px;
  }

  .user-chip {
    padding: 6px 10px;
  }

  .user-name {
    display: none;
  }
}
</style>
