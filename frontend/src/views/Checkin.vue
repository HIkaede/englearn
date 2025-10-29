<template>
  <div class="checkin-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="checkin-content">
      <!-- 打卡卡片 -->
      <el-card class="checkin-card">
        <template #header>
          <div class="card-header">
            <span>每日打卡</span>
            <el-tag v-if="todayCheckin.checked_in" type="success">今日已打卡</el-tag>
          </div>
        </template>
        
        <div v-if="!todayCheckin.checked_in" class="checkin-form">
          <el-form :model="checkinForm" label-width="100px">
            <el-form-item label="学习单词">
              <el-input-number v-model="checkinForm.words_learned" :min="0" />
            </el-form-item>
            <el-form-item label="复习单词">
              <el-input-number v-model="checkinForm.words_reviewed" :min="0" />
            </el-form-item>
            <el-form-item label="学习时长">
              <el-input-number v-model="checkinForm.study_duration" :min="0" />
              <span style="margin-left: 10px">分钟</span>
            </el-form-item>
            <el-form-item label="备注">
              <el-input
                v-model="checkinForm.note"
                type="textarea"
                :rows="3"
                placeholder="记录今天的学习心得..."
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleCheckin" :loading="loading">
                立即打卡
              </el-button>
            </el-form-item>
          </el-form>
        </div>
        
        <div v-else class="checkin-info">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="学习单词">
              {{ todayCheckin.checkin.words_learned }} 个
            </el-descriptions-item>
            <el-descriptions-item label="复习单词">
              {{ todayCheckin.checkin.words_reviewed }} 个
            </el-descriptions-item>
            <el-descriptions-item label="学习时长">
              {{ todayCheckin.checkin.study_duration }} 分钟
            </el-descriptions-item>
            <el-descriptions-item label="打卡时间">
              {{ formatTime(todayCheckin.checkin.created_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="备注" :span="2">
              {{ todayCheckin.checkin.note || '无' }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-card>

      <!-- 统计卡片 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card>
            <el-statistic title="总打卡天数" :value="stats.total_days">
              <template #prefix>
                <el-icon><Calendar /></el-icon>
              </template>
            </el-statistic>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card>
            <el-statistic title="连续打卡" :value="stats.continuous_days">
              <template #prefix>
                <el-icon style="color: #67C23A"><TrendCharts /></el-icon>
              </template>
              <template #suffix>天</template>
            </el-statistic>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card>
            <el-statistic title="本月打卡" :value="stats.month_checkins">
              <template #prefix>
                <el-icon style="color: #409EFF"><Calendar /></el-icon>
              </template>
              <template #suffix>天</template>
            </el-statistic>
          </el-card>
        </el-col>
        <el-col :xs="24" :sm="12" :lg="6">
          <el-card>
            <el-statistic title="总学习时长" :value="Math.round(stats.total_duration / 60)">
              <template #prefix>
                <el-icon style="color: #E6A23C"><Clock /></el-icon>
              </template>
              <template #suffix>小时</template>
            </el-statistic>
          </el-card>
        </el-col>
      </el-row>

      <!-- 打卡日历 -->
      <el-card class="calendar-card">
        <template #header>
          <div class="card-header">
            <span>打卡日历</span>
            <div class="month-selector">
              <el-button @click="changeMonth(-1)" icon="ArrowLeft" circle></el-button>
              <span>{{ currentYear }}年{{ currentMonth }}月</span>
              <el-button @click="changeMonth(1)" icon="ArrowRight" circle></el-button>
            </div>
          </div>
        </template>
        
        <div class="calendar-wrapper">
          <el-calendar v-model="calendarDate">
            <template #date-cell="{ data }">
              <div class="calendar-day" :class="{ 'checked-in': isCheckedIn(data.day) }">
                <span>{{ data.day.split('-').slice(2).join('-') }}</span>
                <el-icon v-if="isCheckedIn(data.day)" class="check-icon"><CircleCheck /></el-icon>
              </div>
            </template>
          </el-calendar>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { checkinAPI } from '@/api/checkin'
import { ElMessage } from 'element-plus'

const router = useRouter()

const loading = ref(false)
const todayCheckin = reactive({
  checked_in: false,
  checkin: null
})

const checkinForm = reactive({
  words_learned: 0,
  words_reviewed: 0,
  study_duration: 0,
  note: ''
})

const stats = reactive({
  total_days: 0,
  continuous_days: 0,
  month_checkins: 0,
  total_duration: 0
})

const calendarDate = ref(new Date())
const currentYear = computed(() => calendarDate.value.getFullYear())
const currentMonth = computed(() => calendarDate.value.getMonth() + 1)
const calendarData = ref({})

const formatTime = (timeStr) => {
  return new Date(timeStr).toLocaleString('zh-CN')
}

const loadTodayCheckin = async () => {
  try {
    const response = await checkinAPI.getTodayCheckin()
    todayCheckin.checked_in = response.checked_in
    todayCheckin.checkin = response.checkin
  } catch (error) {
    console.error('Failed to load today checkin:', error)
  }
}

const loadStats = async () => {
  try {
    const response = await checkinAPI.getCheckinStats()
    Object.assign(stats, response)
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

const loadCalendar = async () => {
  try {
    const response = await checkinAPI.getCheckinCalendar(currentYear.value, currentMonth.value)
    calendarData.value = response.calendar || {}
  } catch (error) {
    console.error('Failed to load calendar:', error)
  }
}

const isCheckedIn = (date) => {
  return !!calendarData.value[date]
}

const changeMonth = (delta) => {
  const newDate = new Date(calendarDate.value)
  newDate.setMonth(newDate.getMonth() + delta)
  calendarDate.value = newDate
  loadCalendar()
}

const handleCheckin = async () => {
  loading.value = true
  try {
    await checkinAPI.checkin(checkinForm)
    ElMessage.success('打卡成功！')
    await loadTodayCheckin()
    await loadStats()
    await loadCalendar()
  } catch (error) {
    console.error('Checkin failed:', error)
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await Promise.all([
    loadTodayCheckin(),
    loadStats(),
    loadCalendar()
  ])
})
</script>

<style scoped>
.checkin-container {
  min-height: 100vh;
  background: linear-gradient(155deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.08));
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
}

.back-btn {
  align-self: flex-start;
  margin-bottom: 24px;
}

.checkin-content {
  width: min(100%, 1200px);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.checkin-card,
.calendar-card {
  border-radius: var(--card-radius);
  border: none;
  box-shadow: 0 22px 45px rgba(102, 126, 234, 0.12);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.checkin-form,
.checkin-info {
  padding: 28px 0;
}

.month-selector {
  display: flex;
  align-items: center;
  gap: 18px;
  font-weight: 600;
  color: #334155;
}

.stats-row {
  margin: 0;
}

.stats-row :deep(.el-col) {
  margin-bottom: 16px;
}

.calendar-wrapper {
  max-width: 100%;
  overflow-x: auto;
}

.calendar-day {
  position: relative;
  min-height: 78px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  transition: background var(--transition-base), transform var(--transition-base);
}

.calendar-day:hover {
  transform: translateY(-2px);
}

.calendar-day.checked-in {
  background: rgba(102, 126, 234, 0.16);
}

.check-icon {
  color: #22c55e;
  font-size: 18px;
  margin-top: 6px;
}

@media (max-width: 1024px) {
  .checkin-container {
    padding: 24px 20px;
  }

  .month-selector {
    gap: 12px;
  }
}

@media (max-width: 768px) {
  .checkin-container {
    padding: 20px 18px;
  }

  .checkin-content {
    gap: 28px;
  }

  .card-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .checkin-form,
  .checkin-info {
    padding: 24px 0;
  }

  .month-selector {
    width: 100%;
    justify-content: space-between;
  }

  .calendar-day {
    min-height: 70px;
  }
}

@media (max-width: 480px) {
  .checkin-container {
    padding: 18px 14px;
  }

  .calendar-day {
    min-height: 64px;
  }
}

@media (min-width: 1025px) {
  .stats-row :deep(.el-col) {
    margin-bottom: 0;
  }
}
</style>

