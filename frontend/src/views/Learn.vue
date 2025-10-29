<template>
  <div class="learn-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="learn-content">
      <el-card v-if="!loading && currentWord" class="word-card">
        <div class="word-header">
          <h1 class="word">{{ currentWord.word }}</h1>
          <div class="pronunciation">
            <span v-if="currentWord.pronunciation_us">
              美 [{{ currentWord.pronunciation_us }}]
            </span>
            <span v-if="currentWord.pronunciation_uk" style="margin-left: 15px">
              英 [{{ currentWord.pronunciation_uk }}]
            </span>
          </div>
        </div>
        
        <div class="word-body">
          <div class="definition">
            <el-tag type="info">{{ currentWord.part_of_speech }}</el-tag>
            <p>{{ currentWord.definition }}</p>
          </div>
          
          <div v-if="currentWord.examples && currentWord.examples.length" class="examples">
            <h3>例句</h3>
            <div v-for="example in currentWord.examples" :key="example.id" class="example-item">
              <p class="example-en">{{ example.sentence_en }}</p>
              <p class="example-cn">{{ example.sentence_cn }}</p>
            </div>
          </div>
        </div>
        
        <div class="word-footer">
          <div class="progress-info">
            <span>进度：{{ currentIndex + 1 }} / {{ totalWords }}</span>
            <el-progress
              :percentage="Math.round(((currentIndex + 1) / totalWords) * 100)"
              :show-text="false"
            />
          </div>
          <div class="actions">
            <el-button
              v-if="currentIndex > 0"
              @click="previousWord"
            >
              上一个
            </el-button>
            <el-button
              type="primary"
              @click="nextWord"
            >
              {{ currentIndex < totalWords - 1 ? '下一个' : '完成' }}
            </el-button>
          </div>
        </div>
      </el-card>
      
      <div v-else-if="loading" class="loading">
        <el-icon class="is-loading" :size="50"><Loading /></el-icon>
        <p>加载中...</p>
      </div>
      
      <el-empty v-else description="今日学习任务已完成！" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { learningAPI } from '@/api/learning'
import { ElMessage } from 'element-plus'

const router = useRouter()

const loading = ref(true)
const words = ref([])
const currentIndex = ref(0)
const learnedWords = ref(new Set())

const currentWord = computed(() => words.value[currentIndex.value])
const totalWords = computed(() => words.value.length)

const loadTodayWords = async () => {
  loading.value = true
  try {
    const response = await learningAPI.getTodayWords()
    words.value = response.new_words || []
    if (words.value.length === 0) {
      ElMessage.info('今日学习任务已完成')
    }
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const markAsLearned = async (wordId) => {
  if (learnedWords.value.has(wordId)) return
  
  try {
    await learningAPI.learnWord({ word_id: wordId })
    learnedWords.value.add(wordId)
  } catch (error) {
    console.error('Failed to mark word as learned:', error)
  }
}

const nextWord = async () => {
  if (currentWord.value) {
    await markAsLearned(currentWord.value.id)
  }
  
  if (currentIndex.value < totalWords.value - 1) {
    currentIndex.value++
  } else {
    ElMessage.success('今日学习任务完成！')
    router.push('/home')
  }
}

const previousWord = () => {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

onMounted(() => {
  loadTodayWords()
})
</script>

<style scoped>
.learn-container {
  min-height: 100vh;
  background: linear-gradient(150deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.06));
  padding: 24px;
  display: flex;
  flex-direction: column;
}

.back-btn {
  align-self: flex-start;
  margin-bottom: 24px;
}

.learn-content {
  width: min(100%, 960px);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.word-card {
  padding: 28px;
  border-radius: var(--card-radius);
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.12);
  border: none;
}

.word-header {
  text-align: center;
  padding: 32px 12px 28px;
  border-bottom: 1px solid rgba(102, 126, 234, 0.12);
}

.word {
  font-size: clamp(32px, 6vw, 52px);
  color: #1f2937;
  margin-bottom: 16px;
  font-weight: 700;
}

.pronunciation {
  color: #64748b;
  font-size: 16px;
}

.word-body {
  padding: 32px 12px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.definition {
  background: rgba(255, 255, 255, 0.8);
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: inset 0 0 0 1px rgba(102, 126, 234, 0.06);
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
  gap: 18px;
}

.examples h3 {
  font-size: 18px;
  color: #1f2937;
}

.example-item {
  background: rgba(102, 126, 234, 0.08);
  padding: 18px;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.example-en {
  font-size: 16px;
  color: #1f2937;
  font-weight: 500;
}

.example-cn {
  font-size: 14px;
  color: #475569;
}

.word-footer {
  border-top: 1px solid rgba(102, 126, 234, 0.12);
  padding: 20px 12px 0;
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
  gap: 18px;
}

.loading {
  text-align: center;
  padding: 60px 20px;
  color: #64748b;
}

@media (max-width: 900px) {
  .learn-container {
    padding: 20px;
  }

  .word-card {
    padding: 24px;
  }
}

@media (max-width: 768px) {
  .back-btn {
    margin-bottom: 20px;
  }

  .word-card {
    padding: 20px;
  }

  .word-body {
    padding: 24px 4px;
  }

  .definition {
    padding: 16px;
  }

  .actions {
    flex-direction: column;
  }
}

@media (max-width: 480px) {
  .learn-container {
    padding: 16px;
  }

  .word-card {
    padding: 18px;
    border-radius: 14px;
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

