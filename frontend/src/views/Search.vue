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
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
          <template #append>
            <el-button @click="handleSearch" :loading="searching">搜索</el-button>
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
      <el-dialog v-model="showDetailDialog" :title="selectedWord?.word" width="600px">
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
            @click="searchQuery = word; handleSearch()"
          >
            {{ word }}
          </el-tag>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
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

const hotWords = ref([
  'abandon', 'ability', 'achieve', 'advantage', 'beautiful',
  'challenge', 'develop', 'environment', 'knowledge', 'opportunity'
])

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
</script>

<style scoped>
.search-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 20px;
}

.back-btn {
  margin-bottom: 20px;
}

.search-content {
  max-width: 900px;
  margin: 0 auto;
}

.search-card {
  margin-bottom: 20px;
  text-align: center;
}

.search-card h2 {
  margin-bottom: 30px;
  color: #333;
}

.results-card {
  margin-bottom: 20px;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.word-item {
  padding: 20px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.word-item:hover {
  border-color: #409EFF;
  background: #f5f7fa;
  transform: translateX(5px);
}

.word-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 10px;
}

.word-header h3 {
  margin: 0;
  color: #333;
  font-size: 24px;
}

.pronunciation {
  color: #666;
  margin-bottom: 10px;
}

.definition {
  color: #333;
  font-size: 16px;
  line-height: 1.6;
}

.word-detail {
  padding: 10px 0;
}

.detail-pronunciation {
  text-align: center;
  color: #666;
  margin-bottom: 20px;
  font-size: 16px;
}

.detail-definition {
  margin-bottom: 30px;
}

.detail-definition p {
  font-size: 18px;
  color: #333;
  margin-top: 15px;
  line-height: 1.6;
}

.detail-examples h4 {
  margin-bottom: 15px;
  color: #333;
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
  margin-bottom: 5px;
}

.example-source {
  font-size: 12px;
  color: #999;
  font-style: italic;
}

.hot-card {
  margin-bottom: 20px;
}

.hot-words {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.hot-word-tag {
  cursor: pointer;
  transition: transform 0.2s;
}

.hot-word-tag:hover {
  transform: scale(1.1);
}
</style>

