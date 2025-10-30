<template>
  <div class="profile-page">
    <section class="profile-hero">
      <div class="hero-layer hero-layer--primary"></div>
      <div class="hero-body">
        <div class="hero-info">
          <el-avatar :src="userStore.user?.avatar" :size="96">
            {{ userStore.user?.nickname?.[0] || 'U' }}
          </el-avatar>
          <div class="hero-text">
            <p class="hero-eyebrow">{{ greeting }}</p>
            <h1 class="hero-title">{{ userStore.user?.nickname || userStore.user?.username }}</h1>
            <p class="hero-subtitle">{{ heroSubtitle }}</p>
            <div class="hero-tags">
              <span class="hero-tag">目标 {{ settingsForm.daily_word_target }} 词/天</span>
              <span class="hero-tag">提醒 {{ settingsForm.reminder_enabled ? '已开启' : '未开启' }}</span>
            </div>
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

    <main class="profile-main">
      <div class="profile-grid">
        <el-card class="profile-card info-card">
          <template #header>
            <div class="card-header">
              <h2>个人信息</h2>
              <p>完善资料，让 EngLearn 更懂你。</p>
            </div>
          </template>

          <el-form :model="profileForm" label-width="110px" class="profile-form">
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" disabled></el-input>
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" disabled></el-input>
            </el-form-item>
            <el-form-item label="昵称">
              <el-input v-model="profileForm.nickname" placeholder="展示在页面上的昵称"></el-input>
            </el-form-item>
            <el-form-item label="头像 URL">
              <el-input v-model="profileForm.avatar" placeholder="支持网络图片链接"></el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" round @click="updateProfile" :loading="updating">
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card class="profile-card settings-card">
          <template #header>
            <div class="card-header">
              <h2>学习设置</h2>
              <p>调整每日节奏与提醒策略。</p>
            </div>
          </template>

          <el-form :model="settingsForm" label-width="130px" class="settings-form">
            <el-form-item label="每日学习目标">
              <div class="input-with-unit">
                <el-input-number
                  v-model="settingsForm.daily_word_target"
                  :min="5"
                  :max="200"
                />
                <span class="unit-text">个单词</span>
              </div>
            </el-form-item>
            <el-form-item label="学习提醒">
              <el-switch v-model="settingsForm.reminder_enabled"></el-switch>
            </el-form-item>
            <el-form-item v-if="settingsForm.reminder_enabled" label="提醒时间">
              <el-time-picker
                v-model="reminderTime"
                format="HH:mm"
                value-format="HH:mm"
                placeholder="选择时间"
                style="width: 100%"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" round @click="updateSettings" :loading="updating">
                保存设置
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>

      <div class="profile-grid secondary">
        <el-card class="profile-card insights-card">
          <template #header>
            <div class="card-header">
              <h2>学习概览</h2>
              <p>掌握核心数据，持续优化投入。</p>
            </div>
          </template>

          <div class="insight-list">
            <div v-for="item in profileHighlights" :key="item.label" class="insight-item">
              <div class="insight-head">
                <span class="insight-label">{{ item.label }}</span>
                <span class="insight-value">{{ item.value }}</span>
              </div>
              <p>{{ item.description }}</p>
            </div>
          </div>
        </el-card>

        <el-card class="profile-card password-card">
          <template #header>
            <div class="card-header">
              <h2>修改密码</h2>
              <p>保障账户安全，定期更换密码。</p>
            </div>
          </template>

          <el-form :model="passwordForm" :rules="passwordRules" ref="passwordFormRef" label-width="120px" class="password-form">
            <el-form-item label="当前密码" prop="old_password">
              <el-input v-model="passwordForm.old_password" type="password" placeholder="请输入当前密码" />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="passwordForm.new_password" type="password" placeholder="至少 6 位字符" />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input v-model="passwordForm.confirm_password" type="password" placeholder="再次输入新密码" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" round @click="changePassword" :loading="changingPassword">
                修改密码
              </el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useUserStore } from '@/store/user'
import { authAPI } from '@/api/auth'
import { ElMessage } from 'element-plus'
import { Collection, Calendar, Trophy } from '@element-plus/icons-vue'

const userStore = useUserStore()

const updating = ref(false)
const changingPassword = ref(false)
const passwordFormRef = ref(null)

const profileForm = reactive({
  username: '',
  email: '',
  nickname: '',
  avatar: ''
})

const settingsForm = reactive({
  daily_word_target: 20,
  reminder_enabled: false
})

const reminderTime = ref('')

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 11) return '早安，学习者'
  if (hour < 14) return '午间充电'
  if (hour < 19) return '下午进步'
  return '夜间复盘'
})

const heroSubtitle = computed(() => {
  const total = userStore.user?.total_words_learned || 0
  if (total === 0) {
    return '完善资料，开启你的个性化学习旅程。'
  }
  return `已累计掌握 ${total} 个单词，继续保持节奏更进一步。`
})

const heroStats = computed(() => [
  {
    label: '累计掌握',
    value: `${userStore.user?.total_words_learned || 0} 词`,
    icon: Collection,
    color: '#6366f1',
    tint: 'rgba(99, 102, 241, 0.16)'
  },
  {
    label: '连续打卡',
    value: `${userStore.user?.continuous_days || 0} 天`,
    icon: Calendar,
    color: '#10b981',
    tint: 'rgba(16, 185, 129, 0.16)'
  },
  {
    label: 'PK 胜利',
    value: `${userStore.user?.total_pk_wins || 0} 场`,
    icon: Trophy,
    color: '#f97316',
    tint: 'rgba(249, 115, 22, 0.16)'
  }
])

const profileHighlights = computed(() => [
  {
    label: '每日目标',
    value: `${settingsForm.daily_word_target} 词`,
    description: '保持稳定输出，积累词汇更轻松。'
  },
  {
    label: '学习提醒',
    value: settingsForm.reminder_enabled ? `每天 ${reminderTime.value || '固定时间'} 提醒` : '尚未开启',
    description: '开启提醒能帮助你养成稳定的学习习惯。'
  },
  {
    label: '累计打卡',
    value: `${userStore.user?.total_days_checkin || 0} 天`,
    description: '坚持就是胜利，再接再厉解锁更多勋章。'
  }
])

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6个字符', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

const loadProfile = () => {
  const user = userStore.user
  if (user) {
    profileForm.username = user.username
    profileForm.email = user.email
    profileForm.nickname = user.nickname || ''
    profileForm.avatar = user.avatar || ''

    settingsForm.daily_word_target = user.daily_word_target || 20
    settingsForm.reminder_enabled = user.reminder_enabled || false
    reminderTime.value = user.reminder_time || ''
  }
}

const updateProfile = async () => {
  updating.value = true
  try {
    await userStore.updateProfile({
      nickname: profileForm.nickname,
      avatar: profileForm.avatar
    })
    ElMessage.success('保存成功')
  } catch (error) {
    console.error('Update profile failed:', error)
  } finally {
    updating.value = false
  }
}

const updateSettings = async () => {
  updating.value = true
  try {
    await userStore.updateProfile({
      daily_word_target: settingsForm.daily_word_target,
      reminder_enabled: settingsForm.reminder_enabled,
      reminder_time: settingsForm.reminder_enabled ? reminderTime.value : null
    })
    ElMessage.success('设置保存成功')
  } catch (error) {
    console.error('Update settings failed:', error)
  } finally {
    updating.value = false
  }
}

const changePassword = async () => {
  if (!passwordFormRef.value) return

  await passwordFormRef.value.validate(async (valid) => {
    if (!valid) return

    changingPassword.value = true
    try {
      await authAPI.changePassword({
        old_password: passwordForm.old_password,
        new_password: passwordForm.new_password
      })
      ElMessage.success('密码修改成功')
      passwordForm.old_password = ''
      passwordForm.new_password = ''
      passwordForm.confirm_password = ''
    } catch (error) {
      console.error('Change password failed:', error)
    } finally {
      changingPassword.value = false
    }
  })
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.profile-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(118, 75, 162, 0.08), rgba(102, 126, 234, 0.04));
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.profile-hero {
  position: relative;
  overflow: hidden;
  padding: 48px 0;
}

.hero-layer {
  position: absolute;
  inset: 0;
  opacity: 0.9;
}

.hero-layer--primary {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.16), rgba(118, 75, 162, 0.18));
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

.hero-info {
  display: flex;
  align-items: center;
  gap: 24px;
}

.hero-text {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.hero-eyebrow {
  letter-spacing: 2px;
  font-size: 13px;
  text-transform: uppercase;
  color: #6366f1;
  font-weight: 600;
}

.hero-title {
  margin: 0;
  font-size: clamp(30px, 4vw, 40px);
  color: #0f172a;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  max-width: 480px;
}

.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.hero-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.9);
  color: #4338ca;
  font-weight: 600;
  font-size: 13px;
  box-shadow: 0 16px 32px rgba(15, 23, 42, 0.12);
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px 32px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 24px 48px rgba(59, 130, 246, 0.18);
}

.hero-stat {
  display: flex;
  gap: 16px;
  align-items: center;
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

.profile-main {
  width: min(100%, var(--content-max-width));
  margin: 0 auto 56px;
  padding: 0 clamp(20px, 5vw, 40px);
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.profile-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 24px;
}

.profile-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.16);
}

.card-header {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.card-header h2 {
  margin: 0;
  font-size: 20px;
  color: #0f172a;
}

.card-header p {
  margin: 0;
  font-size: 14px;
  color: #64748b;
}

.profile-form,
.settings-form,
.password-form {
  padding: 6px 6px 24px;
  display: flex;
  flex-direction: column;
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

.insight-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 6px 6px 24px;
}

.insight-item {
  padding: 18px 20px;
  border-radius: 22px;
  background: rgba(248, 250, 255, 0.9);
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.08);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.insight-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.insight-label {
  font-size: 14px;
  color: #64748b;
}

.insight-value {
  font-size: 18px;
  font-weight: 600;
  color: #0f172a;
}

.insight-item p {
  margin: 0;
  font-size: 13px;
  color: #94a3b8;
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }
}

@media (max-width: 768px) {
  .profile-hero {
    padding: 36px 0;
  }

  .hero-info {
    flex-direction: column;
    align-items: flex-start;
  }

  .hero-tags {
    gap: 8px;
  }
}

@media (max-width: 480px) {
  .hero-tag {
    width: 100%;
    justify-content: center;
  }

  .profile-grid {
    grid-template-columns: 1fr;
  }
}
</style>

