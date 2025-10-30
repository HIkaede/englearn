<template>
  <div class="search-page">
    <section class="search-hero">
      <div class="hero-layer hero-layer--primary"></div>
      <div class="hero-layer hero-layer--accent"></div>
      <div class="hero-body">
        <div class="hero-content">
          <p class="hero-eyebrow">智能词库</p>
          <h1 class="hero-title">单词速查</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
          <div class="hero-search">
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
                <el-button :loading="searching" @click="triggerSearch">搜索</el-button>
              </template>
            </el-input>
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

    <main class="search-main">
      <div class="search-layout">
        <el-card class="search-card results-card">
          <template #header>
            <div class="results-header">
              <h2>搜索结果</h2>
              <span class="results-count">{{ hasSearched ? `${total} 项匹配` : '尚未开始搜索' }}</span>
            </div>
          </template>

          <div class="results-body" v-loading="searching">
            <div v-if="!hasSearched" class="results-placeholder">
              <el-icon class="placeholder-icon"><Search /></el-icon>
              <p>输入你想查询的单词，系统将即时返回释义和例句。</p>
            </div>
            <div v-else-if="searchResults.length === 0" class="results-placeholder">
              <el-empty description="未找到匹配的词条，试试其他关键词" />
            </div>
            <div v-else class="results-list">
              <div
                v-for="word in searchResults"
                :key="word.id"
                class="word-item"
                @click="showWordDetail(word)"
              >
                <div class="word-header">
                  <h3>{{ word.word }}</h3>
                  <el-tag size="small">{{ word.part_of_speech }}</el-tag>
                </div>
                <div class="pronunciation">
                  <span v-if="word.pronunciation_us">美 [{{ word.pronunciation_us }}]</span>
                  <span v-if="word.pronunciation_uk" class="pronunciation-uk">英 [{{ word.pronunciation_uk }}]</span>
                </div>
                <p class="definition">{{ word.definition }}</p>
              </div>
            </div>
          </div>

          <div v-if="hasSearched && searchResults.length > 0" class="pagination">
            <el-pagination
              v-model:current-page="currentPage"
              :page-size="pageSize"
              :total="total"
              layout="prev, pager, next"
              @current-change="handlePageChange"
            />
          </div>
        </el-card>

        <aside class="search-sidebar">
          <el-card class="sidebar-card hot-card">
            <div class="side-header">
              <h3>热门搜索</h3>
              <span class="side-sub">点击即可快速查询</span>
            </div>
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

          <el-card class="sidebar-card tips-card">
            <div class="side-header">
              <h3>检索建议</h3>
              <span class="side-sub">提升搜索命中率</span>
            </div>
            <ul class="tip-list">
              <li v-for="tip in searchTips" :key="tip">{{ tip }}</li>
            </ul>
          </el-card>
        </aside>
      </div>
    </main>

    <el-dialog v-model="showDetailDialog" :title="selectedWord?.word" :width="dialogWidth">
      <div v-if="selectedWord" class="word-detail">
        <div class="detail-pronunciation">
          <span v-if="selectedWord.pronunciation_us">美 [{{ selectedWord.pronunciation_us }}]</span>
          <span v-if="selectedWord.pronunciation_uk" class="pronunciation-uk">英 [{{ selectedWord.pronunciation_uk }}]</span>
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
            <p v-if="example.source" class="example-source">来源：{{ example.source }}</p>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { searchAPI } from '@/api/search'
import { ElMessage } from 'element-plus'
import { Search, TrendCharts, Collection } from '@element-plus/icons-vue'

const searchQuery = ref('')
const searching = ref(false)
const searchResults = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const hasSearched = ref(false)
const lastQuery = ref('')

const showDetailDialog = ref(false)
const selectedWord = ref(null)
const isMobile = ref(false)
const dialogWidth = computed(() => (isMobile.value ? '92%' : '600px'))

const hotWords = ref([
  'abandon',
  'ability',
  'achieve',
  'advantage',
  'beautiful',
  'challenge',
  'develop',
  'environment',
  'knowledge',
  'opportunity'
])

const topHotWords = computed(() => hotWords.value.slice(0, 3).join(' · '))

const heroStats = computed(() => [
  {
    label: '匹配结果',
    value: hasSearched.value ? `${total.value} 条` : '等待检索',
    icon: Search,
    color: '#6366f1',
    tint: 'rgba(99, 102, 241, 0.16)'
  },
  {
    label: '热搜精选',
    value: topHotWords.value,
    icon: TrendCharts,
    color: '#f97316',
    tint: 'rgba(249, 115, 22, 0.16)'
  },
  {
    label: '每页数量',
    value: `${pageSize.value} 条`,
    icon: Collection,
    color: '#10b981',
    tint: 'rgba(16, 185, 129, 0.16)'
  }
])

const heroSubtitle = computed(() => {
  if (!hasSearched.value) return '输入任意词汇，秒级获取释义、词性、发音与例句。'
  if (total.value === 0) return `未能找到与「${lastQuery.value}」相关的结果，换个角度再试试吧。`
  return `已为「${lastQuery.value}」找到 ${total.value} 条结果，继续探索更多用法。`
})

const searchTips = computed(() => [
  '支持英英释义或中文释义关键字混合检索。',
  '想要更精准的结果，可输入完整单词或词性提示。',
  '点击词条即可展开例句与发音，便于快速复习。'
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
    lastQuery.value = searchQuery.value.trim()
    hasSearched.value = true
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
.search-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(56, 189, 248, 0.1), rgba(99, 102, 241, 0.08));
  display: flex;
  flex-direction: column;
  gap: 36px;
}

.search-hero {
  position: relative;
  padding: 48px 0;
  overflow: hidden;
}

.hero-layer {
  position: absolute;
  inset: 0;
}

.hero-layer--primary {
  background: linear-gradient(120deg, rgba(56, 189, 248, 0.18), rgba(59, 130, 246, 0.16));
}

.hero-layer--accent {
  background: radial-gradient(circle at 22% 28%, rgba(116, 185, 255, 0.25), transparent 62%);
}

.hero-body {
  position: relative;
  z-index: 1;
  width: min(100%, calc(var(--content-max-width) + 120px));
  margin: 0 auto;
  padding: 0 clamp(20px, 5vw, 40px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 48px;
}

.hero-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
  max-width: 560px;
}

.hero-eyebrow {
  text-transform: uppercase;
  letter-spacing: 2px;
  font-size: 13px;
  font-weight: 600;
  color: #0ea5e9;
}

.hero-title {
  margin: 0;
  font-size: clamp(34px, 4vw, 46px);
  color: #0f172a;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  line-height: 1.6;
}

.hero-search {
  background: rgba(255, 255, 255, 0.96);
  border-radius: 22px;
  padding: 18px 20px;
  box-shadow: 0 24px 42px rgba(14, 165, 233, 0.18);
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px 32px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 44px rgba(2, 132, 199, 0.18);
}

.hero-stat {
  display: flex;
  align-items: center;
  gap: 16px;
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

.search-main {
  padding: 0 clamp(20px, 5vw, 40px) 56px;
}

.search-layout {
  width: min(100%, var(--content-max-width));
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(0, 0.9fr);
  gap: 28px;
  align-items: start;
}

.search-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 22px 44px rgba(56, 189, 248, 0.16);
}

.results-card :deep(.el-card__header) {
  padding: 24px 32px 0;
  border-bottom: none;
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 12px;
}

.results-header h2 {
  margin: 0;
  font-size: 24px;
  color: #0f172a;
}

.results-count {
  font-size: 14px;
  color: #64748b;
}

.results-body {
  padding: 0 32px 24px;
  min-height: 320px;
  display: flex;
  flex-direction: column;
}

.results-placeholder {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: #64748b;
  text-align: center;
}

.placeholder-icon {
  font-size: 42px;
  color: #38bdf8;
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.word-item {
  padding: 22px;
  border-radius: 18px;
  cursor: pointer;
  background: rgba(248, 250, 255, 0.92);
  box-shadow: inset 0 0 0 1px rgba(2, 132, 199, 0.08);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.word-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 20px 34px rgba(56, 189, 248, 0.22);
}

.word-header {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 10px;
}

.word-header h3 {
  margin: 0;
  font-size: 22px;
  color: #0f172a;
}

.pronunciation {
  color: #64748b;
  font-size: 14px;
  margin-bottom: 8px;
}

.pronunciation-uk {
  margin-left: 14px;
}

.definition {
  margin: 0;
  color: #334155;
  font-size: 16px;
  line-height: 1.6;
}

.pagination {
  padding: 0 32px 28px;
  display: flex;
  justify-content: center;
}

.search-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.sidebar-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 20px 38px rgba(37, 99, 235, 0.12);
  padding: 26px 28px;
}

.side-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.side-header h3 {
  margin: 0;
  font-size: 18px;
  color: #0f172a;
}

.side-sub {
  font-size: 13px;
  color: #94a3b8;
}

.hot-words {
  margin-top: 18px;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hot-word-tag {
  cursor: pointer;
  padding: 8px 16px;
  border-radius: 999px;
  background: rgba(56, 189, 248, 0.12);
  border: 1px solid rgba(56, 189, 248, 0.26);
  color: #0f172a;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.hot-word-tag:hover {
  transform: translateY(-3px);
  box-shadow: 0 16px 26px rgba(56, 189, 248, 0.18);
}

.tip-list {
  margin: 18px 0 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #475569;
  font-size: 14px;
}

.word-detail {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.detail-pronunciation {
  text-align: center;
  color: #64748b;
  font-size: 15px;
}

.detail-definition el-tag {
  margin-bottom: 10px;
}

.detail-definition p {
  margin: 12px 0 0;
  font-size: 16px;
  color: #1f2937;
  line-height: 1.7;
}

.detail-definition :deep(.el-tag) {
  margin-bottom: 10px;
}

.detail-examples {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.detail-examples h4 {
  margin: 0;
  font-size: 15px;
  color: #1f2937;
}

.example-item {
  background: rgba(191, 219, 254, 0.26);
  border-radius: 16px;
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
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

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .search-layout {
    grid-template-columns: 1fr;
  }

  .search-sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .sidebar-card {
    flex: 1 1 280px;
  }
}

@media (max-width: 768px) {
  .search-hero {
    padding: 38px 0;
  }

  .hero-search {
    border-radius: 16px;
    padding: 16px;
  }

  .results-body,
  .pagination {
    padding: 0 20px 20px;
  }
}

@media (max-width: 560px) {
  .hero-stats {
    grid-template-columns: 1fr;
    padding: 22px;
  }

  .search-sidebar {
    flex-direction: column;
  }

  .results-header {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>

