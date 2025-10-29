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
  background: linear-gradient(170deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.05));
  padding: 24px;
  display: flex;
  flex-direction: column;
}

.back-btn {
  align-self: flex-start;
  margin-bottom: 24px;
}

.review-content {
  width: min(100%, 960px);
  margin: 0 auto;
}

.review-card {
  padding: 28px;
  border-radius: var(--card-radius);
  border: none;
  box-shadow: 0 24px 48px rgba(118, 75, 162, 0.12);
}

.word-display {
  text-align: center;
  padding: 48px 12px;
  min-height: 420px;
  display: flex;
  flex-direction: column;
  gap: 28px;
  justify-content: center;
}

.word {
  font-size: clamp(30px, 6vw, 52px);
  color: #1f2937;
  font-weight: 700;
}

.hint {
  padding: 32px 24px;
  border-radius: 16px;
  background: rgba(102, 126, 234, 0.08);
}

.hint p {
  font-size: 18px;
  color: #475569;
  margin-bottom: 18px;
}

.answer-area {
  text-align: left;
  max-width: 640px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.pronunciation {
  color: #64748b;
  font-size: 16px;
  text-align: center;
}

.definition {
  background: rgba(255, 255, 255, 0.8);
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: inset 0 0 0 1px rgba(102, 126, 234, 0.08);
}

.definition p {
  font-size: 18px;
  color: #1f2937;
  margin-top: 15px;
  line-height: 1.7;
}

.examples {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.examples h3 {
  font-size: 18px;
  color: #1f2937;
}

.example-item {
  background: rgba(102, 126, 234, 0.08);
  padding: 18px;
  border-radius: 12px;
}

.example-en {
  font-size: 16px;
  color: #1f2937;
  font-weight: 500;
  margin-bottom: 8px;
}

.example-cn {
  font-size: 14px;
  color: #475569;
}

.review-footer {
  border-top: 1px solid rgba(102, 126, 234, 0.12);
  padding-top: 20px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.progress-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #64748b;
}

.actions {
  display: flex;
  justify-content: center;
  gap: 20px;
  flex-wrap: wrap;
}

.loading {
  text-align: center;
  padding: 60px 20px;
  color: #64748b;
}

@media (max-width: 900px) {
  .review-container {
    padding: 20px;
  }

  .review-card {
    padding: 24px;
  }
}

@media (max-width: 768px) {
  .word-display {
    padding: 40px 8px;
  }

  .answer-area {
    gap: 20px;
  }

  .definition {
    padding: 16px;
  }

  .actions {
    flex-direction: column;
    align-items: stretch;
  }
}

@media (max-width: 480px) {
  .review-container {
    padding: 16px;
  }

  .review-card {
    padding: 18px;
  }

  .definition p,
  .example-en {
    font-size: 15px;
  }

  .example-cn {
    font-size: 13px;
  }
}
</style>

