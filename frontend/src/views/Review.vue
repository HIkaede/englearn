<template>
  <div class="review-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="review-content">
      <el-card v-if="!loading && currentSchedule" class="review-card">
        <div class="word-display">
          <h1 class="word">{{ currentSchedule.word.word }}</h1>
          <div v-if="showAnswer" class="answer-area">
            <div class="pronunciation">
              <span v-if="currentSchedule.word.pronunciation_us">
                美 [{{ currentSchedule.word.pronunciation_us }}]
              </span>
              <span v-if="currentSchedule.word.pronunciation_uk" style="margin-left: 15px">
                英 [{{ currentSchedule.word.pronunciation_uk }}]
              </span>
            </div>
            <div class="definition">
              <el-tag type="info">{{ currentSchedule.word.part_of_speech }}</el-tag>
              <p>{{ currentSchedule.word.definition }}</p>
            </div>
            <div v-if="currentSchedule.word.examples && currentSchedule.word.examples.length" class="examples">
              <h3>例句</h3>
              <div v-for="example in currentSchedule.word.examples" :key="example.id" class="example-item">
                <p class="example-en">{{ example.sentence_en }}</p>
                <p class="example-cn">{{ example.sentence_cn }}</p>
              </div>
            </div>
          </div>
          <div v-else class="hint">
            <p>请回忆这个单词的含义</p>
            <el-button @click="showAnswer = true">显示答案</el-button>
          </div>
        </div>
        
        <div class="review-footer">
          <div class="progress-info">
            <span>进度：{{ currentIndex + 1 }} / {{ totalReviews }}</span>
            <el-progress
              :percentage="Math.round(((currentIndex + 1) / totalReviews) * 100)"
              :show-text="false"
              color="#67C23A"
            />
          </div>
          <div v-if="showAnswer" class="actions">
            <el-button type="danger" @click="submitReview(false)">
              <el-icon><Close /></el-icon>
              不认识
            </el-button>
            <el-button type="success" @click="submitReview(true)">
              <el-icon><Check /></el-icon>
              认识
            </el-button>
          </div>
        </div>
      </el-card>
      
      <div v-else-if="loading" class="loading">
        <el-icon class="is-loading" :size="50"><Loading /></el-icon>
        <p>加载中...</p>
      </div>
      
      <el-empty v-else description="今日复习任务已完成！">
        <el-button type="primary" @click="$router.push('/home')">返回首页</el-button>
      </el-empty>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { reviewAPI } from '@/api/review'
import { ElMessage } from 'element-plus'

const router = useRouter()

const loading = ref(true)
const schedules = ref([])
const currentIndex = ref(0)
const showAnswer = ref(false)

const currentSchedule = computed(() => schedules.value[currentIndex.value])
const totalReviews = computed(() => schedules.value.length)

const loadTodayReviews = async () => {
  loading.value = true
  try {
    const response = await reviewAPI.getTodayReview()
    schedules.value = response.schedules || []
    if (schedules.value.length === 0) {
      ElMessage.info('今日复习任务已完成')
    }
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const submitReview = async (isCorrect) => {
  try {
    await reviewAPI.submitReview({
      word_id: currentSchedule.value.word_id,
      is_correct: isCorrect
    })
    
    if (currentIndex.value < totalReviews.value - 1) {
      currentIndex.value++
      showAnswer.value = false
    } else {
      ElMessage.success('复习完成！')
      router.push('/home')
    }
  } catch (error) {
    ElMessage.error('提交失败')
  }
}

onMounted(() => {
  loadTodayReviews()
})
</script>

<style scoped>
.review-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 20px;
}

.back-btn {
  margin-bottom: 20px;
}

.review-content {
  max-width: 800px;
  margin: 0 auto;
}

.review-card {
  padding: 20px;
}

.word-display {
  text-align: center;
  padding: 50px 0;
  min-height: 400px;
}

.word {
  font-size: 48px;
  color: #333;
  margin-bottom: 30px;
}

.hint {
  padding: 30px;
}

.hint p {
  font-size: 18px;
  color: #666;
  margin-bottom: 20px;
}

.answer-area {
  text-align: left;
  max-width: 600px;
  margin: 0 auto;
}

.pronunciation {
  color: #666;
  font-size: 16px;
  margin-bottom: 20px;
  text-align: center;
}

.definition {
  margin-bottom: 30px;
}

.definition p {
  font-size: 18px;
  color: #333;
  margin-top: 15px;
  line-height: 1.6;
}

.examples h3 {
  font-size: 18px;
  color: #333;
  margin-bottom: 15px;
}

.example-item {
  background: #f9f9f9;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 15px;
}

.example-en {
  font-size: 16px;
  color: #333;
  margin-bottom: 10px;
}

.example-cn {
  font-size: 14px;
  color: #666;
}

.review-footer {
  border-top: 1px solid #eee;
  padding-top: 20px;
}

.progress-info {
  margin-bottom: 15px;
}

.progress-info span {
  display: block;
  margin-bottom: 10px;
  color: #666;
}

.actions {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.loading {
  text-align: center;
  padding: 50px;
  color: #666;
}
</style>

