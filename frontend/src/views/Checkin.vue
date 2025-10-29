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
        <el-col :span="6">
          <el-card>
            <el-statistic title="总打卡天数" :value="stats.total_days">
              <template #prefix>
                <el-icon><Calendar /></el-icon>
              </template>
            </el-statistic>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card>
            <el-statistic title="连续打卡" :value="stats.continuous_days">
              <template #prefix>
                <el-icon style="color: #67C23A"><TrendCharts /></el-icon>
              </template>
              <template #suffix>天</template>
            </el-statistic>
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card>
            <el-statistic title="本月打卡" :value="stats.month_checkins">
              <template #prefix>
                <el-icon style="color: #409EFF"><Calendar /></el-icon>
              </template>
              <template #suffix>天</template>
            </el-statistic>
          </el-card>
        </el-col>
        <el-col :span="6">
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
        
        <el-calendar v-model="calendarDate">
          <template #date-cell="{ data }">
            <div class="calendar-day" :class="{ 'checked-in': isCheckedIn(data.day) }">
              <span>{{ data.day.split('-').slice(2).join('-') }}</span>
              <el-icon v-if="isCheckedIn(data.day)" class="check-icon"><CircleCheck /></el-icon>
            </div>
          </template>
        </el-calendar>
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
  background: #f5f7fa;
  padding: 20px;
}

.back-btn {
  margin-bottom: 20px;
}

.checkin-content {
  max-width: 1200px;
  margin: 0 auto;
}

.checkin-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.checkin-form {
  padding: 20px 0;
}

.checkin-info {
  padding: 20px 0;
}

.stats-row {
  margin-bottom: 20px;
}

.calendar-card {
  margin-bottom: 20px;
}

.month-selector {
  display: flex;
  align-items: center;
  gap: 15px;
}

.calendar-day {
  position: relative;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.calendar-day.checked-in {
  background: #f0f9ff;
  border-radius: 8px;
}

.check-icon {
  color: #67C23A;
  font-size: 20px;
  margin-top: 5px;
}
</style>

