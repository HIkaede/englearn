<template>
  <div class="search-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="search-content">
      <el-card class="search-card">
        <h2>单词速查</h2>
        <el-input
          v-model="searchQuery"
          placeholder="输入单词或释义..."
          size="large"
          clearable
          @keyup.enter="triggerSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="triggerSearch" :loading="searching">搜索</el-button>
          </template>
        </el-input>
      </el-card>

      <!-- 搜索结果 -->
      <el-card v-if="searchResults.length > 0" class="results-card">
        <template #header>
          <span>搜索结果 ({{ total }})</span>
        </template>

        <div class="results-list">
          <div v-for="word in searchResults" :key="word.id" class="word-item" @click="showWordDetail(word)">
            <div class="word-header">
              <h3>{{ word.word }}</h3>
              <el-tag size="small">{{ word.part_of_speech }}</el-tag>
            </div>
            <div class="pronunciation">
              <span v-if="word.pronunciation_us">美 [{{ word.pronunciation_us }}]</span>
              <span v-if="word.pronunciation_uk" style="margin-left: 15px">英 [{{ word.pronunciation_uk }}]</span>
            </div>
            <div class="definition">{{ word.definition }}</div>
          </div>
        </div>

        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="handlePageChange"
          style="margin-top: 20px; text-align: center;"
        />
      </el-card>

      <!-- 单词详情对话框 -->
  <el-dialog v-model="showDetailDialog" :title="selectedWord?.word" :width="dialogWidth">
        <div v-if="selectedWord" class="word-detail">
          <div class="detail-pronunciation">
            <span v-if="selectedWord.pronunciation_us">美 [{{ selectedWord.pronunciation_us }}]</span>
            <span v-if="selectedWord.pronunciation_uk" style="margin-left: 15px">英 [{{ selectedWord.pronunciation_uk }}]</span>
          </div>
          
          <div class="detail-definition">
            <el-tag>{{ selectedWord.part_of_speech }}</el-tag>
            <p>{{ selectedWord.definition }}</p>
          </div>

          <div v-if="selectedWord.examples && selectedWord.examples.length" class="detail-examples">
            <h4>例句</h4>
            <div v-for="example in selectedWord.examples" :key="example.id" class="example-item">
              <p class="example-en">{{ example.sentence_en }}</p>
              <p class="example-cn">{{ example.sentence_cn }}</p>
              <p v-if="example.source" class="example-source">
                来源：{{ example.source }}
              </p>
            </div>
          </div>
        </div>
      </el-dialog>

      <!-- 热门搜索 -->
      <el-card class="hot-card">
        <template #header>
          <span>热门单词</span>
        </template>
        <div class="hot-words">
          <el-tag
            v-for="(word, index) in hotWords"
            :key="index"
            class="hot-word-tag"
            @click="selectHotWord(word)"
          >
            {{ word }}
          </el-tag>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { searchAPI } from '@/api/search'
import { ElMessage } from 'element-plus'

const searchQuery = ref('')
const searching = ref(false)
const searchResults = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const showDetailDialog = ref(false)
const selectedWord = ref(null)
const isMobile = ref(false)
const dialogWidth = computed(() => (isMobile.value ? '92%' : '600px'))

const hotWords = ref([
  'abandon', 'ability', 'achieve', 'advantage', 'beautiful',
  'challenge', 'develop', 'environment', 'knowledge', 'opportunity'
])

const updateIsMobile = () => {
  isMobile.value = window.innerWidth <= 768
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) {
    ElMessage.warning('请输入搜索内容')
    return
  }

  searching.value = true
  try {
    const response = await searchAPI.searchWords({
      q: searchQuery.value,
      page: currentPage.value,
      per_page: pageSize.value
    })
    searchResults.value = response.words
    total.value = response.total
  } catch (error) {
    ElMessage.error('搜索失败')
  } finally {
    searching.value = false
  }
}

const triggerSearch = () => {
  currentPage.value = 1
  handleSearch()
}

const selectHotWord = (word) => {
  searchQuery.value = word
  triggerSearch()
}

const handlePageChange = () => {
  handleSearch()
}

const showWordDetail = async (word) => {
  selectedWord.value = word
  
  // 如果没有例句，尝试加载完整信息
  if (!word.examples || word.examples.length === 0) {
    try {
      const response = await searchAPI.quickSearch(word.word)
      if (response.found) {
        selectedWord.value = response.word
      }
    } catch (error) {
      console.error('Failed to load word details:', error)
    }
  }
  
  showDetailDialog.value = true
}

onMounted(() => {
  updateIsMobile()
  window.addEventListener('resize', updateIsMobile)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateIsMobile)
})
</script>

<style scoped>
.search-container {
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

.search-content {
  width: min(100%, 960px);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.search-card,
.results-card,
.hot-card {
  border-radius: var(--card-radius);
  border: none;
  box-shadow: 0 22px 48px rgba(102, 126, 234, 0.12);
}

.search-card {
  text-align: center;
  padding-bottom: 12px;
}

.search-card h2 {
  margin-bottom: 24px;
  color: #1f2937;
  font-size: clamp(24px, 4vw, 30px);
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.word-item {
  padding: 22px;
  border-radius: 16px;
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base);
  background: rgba(255, 255, 255, 0.9);
  box-shadow: inset 0 0 0 1px rgba(102, 126, 234, 0.08);
}

.word-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 18px 36px rgba(102, 126, 234, 0.16);
}

.word-header {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 12px;
}

.word-header h3 {
  margin: 0;
  color: #1f2937;
  font-size: 22px;
}

.pronunciation {
  color: #64748b;
  margin-bottom: 8px;
}

.definition {
  color: #334155;
  font-size: 16px;
  line-height: 1.7;
}

.word-detail {
  padding: 6px 0;
}

.detail-pronunciation {
  text-align: center;
  color: #64748b;
  margin-bottom: 18px;
  font-size: 16px;
}

.detail-definition {
  margin-bottom: 24px;
}

.detail-definition p {
  font-size: 17px;
  color: #1f2937;
  margin-top: 14px;
  line-height: 1.7;
}

.detail-examples {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.detail-examples h4 {
  margin-bottom: 6px;
  color: #1f2937;
}

.example-item {
  background: rgba(102, 126, 234, 0.08);
  padding: 16px;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.example-en {
  font-size: 15px;
  color: #1f2937;
  font-weight: 500;
}

.example-cn {
  font-size: 14px;
  color: #475569;
}

.example-source {
  font-size: 12px;
  color: #94a3b8;
  font-style: italic;
}

.hot-words {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hot-word-tag {
  cursor: pointer;
  transition: transform var(--transition-base), box-shadow var(--transition-base);
  padding: 8px 14px;
  border-radius: 999px;
  background: rgba(102, 126, 234, 0.12);
  border: 1px solid rgba(102, 126, 234, 0.2);
}

.hot-word-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 24px rgba(102, 126, 234, 0.12);
}

@media (max-width: 900px) {
  .search-container {
    padding: 24px 20px;
  }

  .word-item {
    padding: 20px;
  }
}

@media (max-width: 768px) {
  .search-container {
    padding: 20px 18px;
  }

  .word-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .definition {
    font-size: 15px;
  }
}

@media (max-width: 480px) {
  .search-container {
    padding: 18px 14px;
  }

  .word-item {
    padding: 18px;
    border-radius: 14px;
  }
}
</style>

