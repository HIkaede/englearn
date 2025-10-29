<template>
  <div class="profile-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="profile-content">
      <!-- 个人信息卡片 -->
      <el-card class="info-card">
        <template #header>
          <span>个人信息</span>
        </template>
        
        <div class="profile-info">
          <el-avatar :src="userStore.user?.avatar" :size="100">
            {{ userStore.user?.nickname?.[0] || 'U' }}
          </el-avatar>
          
          <el-form :model="profileForm" label-width="120px" class="profile-form">
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" disabled></el-input>
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" disabled></el-input>
            </el-form-item>
            <el-form-item label="昵称">
              <el-input v-model="profileForm.nickname"></el-input>
            </el-form-item>
            <el-form-item label="头像URL">
              <el-input v-model="profileForm.avatar"></el-input>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="updateProfile" :loading="updating">
                保存修改
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-card>

      <!-- 学习设置卡片 -->
      <el-card class="settings-card">
        <template #header>
          <span>学习设置</span>
        </template>
        
        <el-form :model="settingsForm" label-width="120px">
          <el-form-item label="每日学习目标">
            <el-input-number
              v-model="settingsForm.daily_word_target"
              :min="5"
              :max="200"
            ></el-input-number>
            <span style="margin-left: 10px">个单词</span>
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
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="updateSettings" :loading="updating">
              保存设置
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 学习统计卡片 -->
      <el-card class="stats-card">
        <template #header>
          <span>学习统计</span>
        </template>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-statistic title="总学习单词" :value="userStore.user?.total_words_learned || 0">
              <template #prefix>
                <el-icon><Reading /></el-icon>
              </template>
            </el-statistic>
          </el-col>
          <el-col :span="12">
            <el-statistic title="连续打卡" :value="userStore.user?.continuous_days || 0">
              <template #prefix>
                <el-icon style="color: #67C23A"><Calendar /></el-icon>
              </template>
              <template #suffix>天</template>
            </el-statistic>
          </el-col>
        </el-row>
        
        <el-row :gutter="20" style="margin-top: 20px">
          <el-col :span="12">
            <el-statistic title="总打卡天数" :value="userStore.user?.total_days_checkin || 0">
              <template #prefix>
                <el-icon style="color: #409EFF"><Calendar /></el-icon>
              </template>
              <template #suffix>天</template>
            </el-statistic>
          </el-col>
          <el-col :span="12">
            <el-statistic title="PK胜利" :value="userStore.user?.total_pk_wins || 0">
              <template #prefix>
                <el-icon style="color: #E6A23C"><Trophy /></el-icon>
              </template>
              <template #suffix>场</template>
            </el-statistic>
          </el-col>
        </el-row>
      </el-card>

      <!-- 密码修改卡片 -->
      <el-card class="password-card">
        <template #header>
          <span>修改密码</span>
        </template>
        
        <el-form :model="passwordForm" :rules="passwordRules" ref="passwordFormRef" label-width="120px">
          <el-form-item label="当前密码" prop="old_password">
            <el-input v-model="passwordForm.old_password" type="password"></el-input>
          </el-form-item>
          <el-form-item label="新密码" prop="new_password">
            <el-input v-model="passwordForm.new_password" type="password"></el-input>
          </el-form-item>
          <el-form-item label="确认密码" prop="confirm_password">
            <el-input v-model="passwordForm.confirm_password" type="password"></el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="changePassword" :loading="changingPassword">
              修改密码
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/store/user'
import { authAPI } from '@/api/auth'
import { ElMessage } from 'element-plus'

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
.profile-container {
  min-height: 100vh;
  background: linear-gradient(160deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.08));
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
}

.back-btn {
  align-self: flex-start;
  margin-bottom: 24px;
}

.profile-content {
  width: min(100%, 960px);
  margin: 0 auto;
  display: grid;
  gap: 24px;
}

.info-card,
.settings-card,
.stats-card,
.password-card {
  border-radius: var(--card-radius);
  border: none;
  box-shadow: 0 18px 40px rgba(102, 126, 234, 0.12);
}

.profile-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 28px;
  padding-top: 12px;
}

.profile-form {
  width: min(100%, 520px);
}

.settings-card :deep(.el-form-item__content) {
  display: flex;
  align-items: center;
  gap: 12px;
}

.stats-card :deep(.el-statistic) {
  text-align: center;
  padding: 12px 0;
}

@media (max-width: 900px) {
  .profile-container {
    padding: 24px 18px;
  }

  .profile-content {
    gap: 20px;
  }
}

@media (max-width: 600px) {
  .profile-container {
    padding: 20px 16px;
  }

  .profile-content {
    gap: 18px;
  }

  .settings-card :deep(.el-form-item__content) {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>

