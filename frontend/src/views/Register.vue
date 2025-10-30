<template>
  <div class="auth-page register-page">
    <div class="auth-hero">
      <div class="hero-overlay"></div>
      <div class="hero-body">
        <h1 class="hero-title">创建你的 EngLearn 账号</h1>
        <p class="hero-subtitle">解锁词汇学习、复习巩固、社区交流等完整体验，从今天开始记录每一次进步。</p>
        <ul class="hero-highlights">
          <li>AI 驱动的艾宾浩斯记忆节奏，告别死记硬背</li>
          <li>多维统计面板，随时掌握学习趋势</li>
          <li>与社区伙伴互助成长，交流学习灵感</li>
        </ul>
      </div>
    </div>

    <div class="auth-card">
      <div class="card-header">
        <h2>注册新账户</h2>
        <p>填写基本信息，即可加入 EngLearn 学习社区。</p>
      </div>
      <el-form ref="formRef" :model="form" :rules="rules" class="auth-form">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名" size="large" prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="email">
          <el-input v-model="form.email" placeholder="邮箱" size="large" prefix-icon="Message" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" type="password" placeholder="密码" size="large" prefix-icon="Lock" />
        </el-form-item>
        <el-form-item prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="确认密码"
            size="large"
            prefix-icon="Lock"
            @keyup.enter="handleRegister"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" round :loading="loading" @click="handleRegister">
            注册
          </el-button>
        </el-form-item>
      </el-form>
      <div class="card-footer">
        <span>已有账号？</span>
        <router-link to="/login">前往登录</router-link>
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
  email: '',
  password: '',
  confirmPassword: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3-20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少 6 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    try {
      await userStore.register({
        username: form.username,
        email: form.email,
        password: form.password
      })
      ElMessage.success('注册成功')
      router.push('/home')
    } catch (error) {
      console.error('Register error:', error)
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
  background: radial-gradient(circle at top right, rgba(79, 70, 229, 0.16), transparent 52%),
    linear-gradient(135deg, rgba(14, 165, 233, 0.12), rgba(59, 130, 246, 0.18));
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
  background: linear-gradient(150deg, rgba(14, 165, 233, 0.8), rgba(59, 130, 246, 0.78));
  border-radius: 0 48px 48px 0;
}

.hero-body {
  position: relative;
  z-index: 1;
  max-width: 440px;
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
  color: #2563eb;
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

