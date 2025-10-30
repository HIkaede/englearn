<template>
  <div class="auth-page login-page">
    <div class="auth-hero">
      <div class="hero-overlay"></div>
      <div class="hero-body">
        <h1 class="hero-title">欢迎回到 EngLearn</h1>
        <p class="hero-subtitle">智能复习规划 · 数据驱动成长 · 社区实时互动，重新点燃你的英语学习节奏。</p>
        <ul class="hero-highlights">
          <li>个性化记忆曲线，帮你巩固每个词汇</li>
          <li>每日学习仪表盘，掌控进度与成就</li>
          <li>随时参与 PK 对战，与伙伴同台竞速</li>
        </ul>
      </div>
    </div>

    <div class="auth-card">
      <div class="card-header">
        <h2>账号登录</h2>
        <p>请输入注册时使用的用户名与密码。</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" class="auth-form">
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="用户名"
            size="large"
            prefix-icon="User"
          />
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码"
            size="large"
            prefix-icon="Lock"
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" round :loading="loading" @click="handleLogin">
            登录
          </el-button>
        </el-form-item>
      </el-form>
      <div class="card-footer">
        <span>还没有账号？</span>
        <router-link to="/register">创建新账户</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)
const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    try {
      await userStore.login(form)
      ElMessage.success('登录成功')
      router.push('/home')
    } catch (error) {
      console.error('Login error:', error)
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 0.9fr);
  background: radial-gradient(circle at top left, rgba(59, 130, 246, 0.18), transparent 55%),
    linear-gradient(135deg, rgba(99, 102, 241, 0.12), rgba(129, 140, 248, 0.18));
}

.auth-hero {
  position: relative;
  padding: clamp(36px, 8vw, 64px);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.hero-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(160deg, rgba(79, 70, 229, 0.78), rgba(14, 165, 233, 0.72));
  border-radius: 0 48px 48px 0;
}

.hero-body {
  position: relative;
  z-index: 1;
  max-width: 420px;
  color: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.hero-title {
  margin: 0;
  font-size: clamp(32px, 5vw, 42px);
  line-height: 1.2;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  line-height: 1.7;
  color: rgba(226, 232, 240, 0.92);
}

.hero-highlights {
  margin: 0;
  padding: 0 0 0 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  font-size: 14px;
}

.hero-highlights li {
  color: rgba(226, 232, 240, 0.92);
}

.auth-card {
  padding: clamp(36px, 6vw, 64px);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 24px;
}

.card-header {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.card-header h2 {
  margin: 0;
  font-size: 28px;
  color: #0f172a;
}

.card-header p {
  margin: 0;
  color: #64748b;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.auth-form :deep(.el-button) {
  width: 100%;
}

.card-footer {
  color: #475569;
  font-size: 14px;
}

.card-footer a {
  margin-left: 6px;
  color: #4f46e5;
  font-weight: 600;
  text-decoration: none;
}

.card-footer a:hover {
  text-decoration: underline;
}

@media (max-width: 1080px) {
  .auth-page {
    grid-template-columns: 1fr;
  }

  .auth-hero {
    border-radius: 0 0 48px 48px;
  }

  .hero-overlay {
    border-radius: 0 0 48px 48px;
  }
}

@media (max-width: 640px) {
  .auth-hero {
    padding: 48px 24px;
  }

  .auth-card {
    padding: 40px 24px 56px;
  }
}

@media (max-width: 420px) {
  .hero-highlights {
    padding-left: 16px;
  }
}
</style>

