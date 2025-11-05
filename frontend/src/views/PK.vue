<template>
  <div class="pk-page">
    <section class="pk-hero">
      <div class="hero-layer hero-layer--primary"></div>
      <div class="hero-layer hero-layer--accent"></div>
      <div class="hero-body">
        <div class="hero-intro">
          <p class="hero-eyebrow">PK 对战 · 实时切磋</p>
          <h1 class="hero-title">{{ heroTitle }}</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
          <div class="hero-tags">
            <span class="hero-tag">
              <el-icon><Clock /></el-icon>
              {{ matchCountdownLabel }}
            </span>
            <span class="hero-tag hero-tag--alt">
              <el-icon><Trophy /></el-icon>
              累计 {{ userStore.user?.total_pk_wins || 0 }} 场胜利
            </span>
          </div>
        </div>
        <div class="hero-stats">
          <div
            v-for="item in heroStats"
            :key="item.label"
            class="hero-stat"
          >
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

    <main class="pk-main">
      <div class="pk-layout">
        <el-card class="pk-card match-card">
          <div v-if="!currentMatch" class="mode-state">
            <div class="mode-header">
              <h2>选择对战模式</h2>
              <p>快速匹配实力相近的学习者，检验你的词汇反应力。</p>
            </div>
            <div class="mode-grid">
              <div class="mode-item" @click="startRandomMatch">
                <div class="mode-icon">
                  <el-icon><UserFilled /></el-icon>
                </div>
                <h3>随机匹配</h3>
                <p>系统将自动匹配一位在线对手</p>
              </div>
            </div>
            <el-divider />
            <div class="mode-settings">
              <h4>战局设置</h4>
              <el-form :model="matchSettings" label-width="96px" class="settings-form">
                <el-form-item label="单词数量">
                  <el-select v-model="matchSettings.word_count" placeholder="选择题量">
                    <el-option label="10 个" :value="10" />
                    <el-option label="20 个" :value="20" />
                    <el-option label="30 个" :value="30" />
                  </el-select>
                </el-form-item>
                <el-form-item label="时间限制">
                  <el-select v-model="matchSettings.time_limit" placeholder="选择时长">
                    <el-option label="3 分钟" :value="180" />
                    <el-option label="5 分钟" :value="300" />
                    <el-option label="10 分钟" :value="600" />
                  </el-select>
                </el-form-item>
              </el-form>
            </div>
          </div>

          <div v-else-if="currentMatch.status === 'waiting'" class="waiting-state">
            <el-icon class="waiting-spinner" :size="64"><Loading /></el-icon>
            <h2>正在为你寻找对手...</h2>
            <p>通常 30 秒内即可匹配成功，请稍候。</p>
            <el-button type="danger" round @click="cancelMatch">取消匹配</el-button>
          </div>

          <div v-else-if="currentMatch.status === 'ongoing' && currentWord" class="battle-state">
            <div class="battle-scoreboard">
              <div class="player-card">
                <el-avatar :src="currentMatch.challenger.avatar" size="large">
                  {{ currentMatch.challenger.nickname?.[0] || 'C' }}
                </el-avatar>
                <div class="player-meta">
                  <span class="player-name">{{ currentMatch.challenger.nickname }}</span>
                  <span class="player-score">{{ challengerScore }}</span>
                </div>
              </div>
              <div class="battle-vs">VS</div>
              <div class="player-card">
                <el-avatar :src="currentMatch.opponent.avatar" size="large">
                  {{ currentMatch.opponent.nickname?.[0] || 'O' }}
                </el-avatar>
                <div class="player-meta">
                  <span class="player-name">{{ currentMatch.opponent.nickname }}</span>
                  <span class="player-score opponent">{{ opponentScore }}</span>
                </div>
              </div>
            </div>

            <div class="question-meta">
              <span>第 {{ currentQuestionIndex + 1 }} / {{ totalQuestions }} 题</span>
              <el-progress :percentage="progressPercentage" :show-text="false" />
            </div>

            <div class="word-display">
              <span class="word-label">请选出最合适的释义</span>
              <h1 class="word">{{ currentWord.word }}</h1>
            </div>

            <div class="option-grid">
              <el-button
                v-for="(option, index) in options"
                :key="index"
                :type="selectedOption === index ? 'primary' : 'default'"
                class="option-button"
                size="large"
                @click="selectOption(index)"
              >
                {{ option }}
              </el-button>
            </div>

            <div class="battle-actions">
              <el-button
                type="primary"
                size="large"
                round
                :disabled="selectedOption === null"
                @click="submitAnswer"
              >
                提交答案
              </el-button>
            </div>
          </div>

          <div v-else-if="currentMatch.status === 'finished'" class="result-state">
            <div class="result-banner" :class="{ 'is-win': isWinner, 'is-draw': !currentMatch.winner_id }">
              <el-icon v-if="isWinner" :size="70"><Trophy /></el-icon>
              <h2>{{ resultTitle }}</h2>
              <p>{{ resultSubtitle }}</p>
            </div>

            <div class="result-scores">
              <div class="result-card__item">
                <span class="player">{{ currentMatch.challenger.nickname }}</span>
                <span class="score">{{ challengerScore }}</span>
              </div>
              <div class="result-card__item">
                <span class="player">{{ currentMatch.opponent.nickname }}</span>
                <span class="score opponent">{{ opponentScore }}</span>
              </div>
            </div>

            <div class="result-actions">
              <el-button round @click="resetMatch">再来一局</el-button>
              <el-button type="primary" round @click="router.push('/home')">返回首页</el-button>
            </div>
          </div>

          <el-empty v-else description="正在准备对局数据，请稍候" />
        </el-card>

        <aside class="pk-sidebar">
          <el-card class="side-card leaderboard-card">
            <template #header>
              <div class="side-header">
                <h3>实时排行榜</h3>
                <span class="side-sub">冲击榜首，展示学习实力</span>
              </div>
            </template>
            <el-table :data="leaderboard" size="small" class="leaderboard-table">
              <el-table-column prop="rank" label="排名" width="80">
                <template #default="{ row }">
                  <el-tag v-if="row.rank <= 3" :type="row.rank === 1 ? 'danger' : row.rank === 2 ? 'warning' : 'info'">
                    {{ row.rank }}
                  </el-tag>
                  <span v-else>{{ row.rank }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="nickname" label="昵称" min-width="120" />
              <el-table-column prop="total_wins" label="胜场" width="100" />
            </el-table>
          </el-card>

          <el-card class="side-card tips-card">
            <div class="side-header">
              <h3>对战小贴士</h3>
              <span class="side-sub">保持节奏，快速作答</span>
            </div>
            <ul class="tips-list">
              <li v-for="tip in matchTips" :key="tip">{{ tip }}</li>
            </ul>
          </el-card>
        </aside>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { pkAPI } from '@/api/pk'
import { ElMessage } from 'element-plus'
import {
  UserFilled,
  Loading,
  Trophy,
  Clock,
  Collection,
  Medal,
  ChatLineRound
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const currentMatch = ref(null)
const matchSettings = reactive({
  word_count: 10,
  time_limit: 300
})

const words = ref([])
const optionSets = ref({})
const currentQuestionIndex = ref(0)
const selectedOption = ref(null)
const userAnswers = ref([])
const leaderboard = ref([])
const pollTimer = ref(null)

const shuffleArray = (input) => {
  const array = [...input]
  for (let i = array.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[array[i], array[j]] = [array[j], array[i]]
  }
  return array
}

const buildOptionSet = (word, wordList) => {
  const definition = word.definition || '暂无释义'
  const pool = wordList
    .filter((item) => item.id !== word.id && item.definition)
    .map((item) => item.definition)

  const uniquePool = [...new Set(pool)]
  const distractors = shuffleArray(uniquePool).slice(0, 3)

  while (distractors.length < 3) {
    distractors.push(`选项 ${String.fromCharCode(65 + distractors.length)}`)
  }

  return shuffleArray([definition, ...distractors])
}

const createOptionSets = (wordList) => {
  const sets = {}
  wordList.forEach((word) => {
    sets[word.id] = buildOptionSet(word, wordList)
  })
  return sets
}

const currentWord = computed(() => words.value[currentQuestionIndex.value])
const totalQuestions = computed(() => words.value.length)
const progressPercentage = computed(() => {
  if (!totalQuestions.value) return 0
  return Math.min(100, Math.round(((currentQuestionIndex.value + 1) / totalQuestions.value) * 100))
})

const challengerScore = ref(0)
const opponentScore = ref(0)
const answeredQuestions = computed(() => userAnswers.value.length)

const isWinner = computed(() => currentMatch.value?.winner_id === userStore.user?.id)
const topPlayerName = computed(() => leaderboard.value?.[0]?.nickname || '—')

const matchStatus = computed(() => currentMatch.value?.status || 'idle')

const heroTitle = computed(() => {
  if (matchStatus.value === 'waiting') return '正在寻找旗鼓相当的对手'
  if (matchStatus.value === 'ongoing') return '实时对战进行中'
  if (matchStatus.value === 'finished') return '本轮对战已结束'
  return '选择模式开启一场高能对战'
})

const heroSubtitle = computed(() => {
  if (matchStatus.value === 'waiting') {
    return '系统正为你匹配对手，保持专注，随时备战。'
  }
  if (matchStatus.value === 'ongoing') {
    return `当前第 ${currentQuestionIndex.value + 1} 题，领先优势取决于你的反应。`
  }
  if (matchStatus.value === 'finished') {
    return isWinner.value ? '精彩绝伦的胜利，下一个挑战已经在路上。' : '总结本局经验，再接再厉。'
  }
  return '与全球学习者实时切磋，检验与提升你的英语词汇力。'
})

const matchCountdownLabel = computed(() => {
  if (!currentMatch.value) return '选择匹配模式'
  if (matchStatus.value === 'waiting') return '匹配中'
  if (matchStatus.value === 'ongoing') return `题目 ${currentQuestionIndex.value + 1}/${totalQuestions.value || 0}`
  if (matchStatus.value === 'finished') return '对战已结束'
  return '准备开始'
})

const heroStats = computed(() => [
  {
    label: '累计胜场',
    value: `${userStore.user?.total_pk_wins || 0} 场`,
    icon: Trophy,
    color: '#f59e0b',
    tint: 'rgba(245, 158, 11, 0.16)'
  },
  {
    label: '已答题目',
    value: `${answeredQuestions.value} 题`,
    icon: Collection,
    color: '#6366f1',
    tint: 'rgba(99, 102, 241, 0.16)'
  },
  {
    label: '榜首昵称',
    value: topPlayerName.value,
    icon: Medal,
    color: '#10b981',
    tint: 'rgba(16, 185, 129, 0.16)'
  }
])

const matchTips = computed(() => {
  if (!currentMatch.value) {
    return [
      '选择熟悉的题量和时长，从容进入状态。',
      '战前快速回顾近期高频词汇，提高命中率。',
      '保持稳定节奏，快速但不盲目。'
    ]
  }
  if (matchStatus.value === 'waiting') {
    return [
      '匹配成功后将立即开始作答，请提前准备。',
      '想要取胜，记得关注释义中的关键差异。'
    ]
  }
  if (matchStatus.value === 'ongoing') {
    return [
      '优先排除明显错误选项，再在剩余选项中权衡。',
      '遭遇不确定题目时保持冷静，避免连续失误。'
    ]
  }
  return [
    '赛后复盘关键错题，记录新的易混淆释义。',
    '调整对战设置，挑战更高难度或更短时限。'
  ]
})

const options = computed(() => {
  if (!currentWord.value) return []
  if (!optionSets.value[currentWord.value.id]) {
    optionSets.value[currentWord.value.id] = buildOptionSet(currentWord.value, words.value)
  }
  return optionSets.value[currentWord.value.id]
})

const resultTitle = computed(() => {
  if (!currentMatch.value) return '对战结束'
  if (!currentMatch.value.winner_id) return '旗鼓相当，战成平手'
  return isWinner.value ? '恭喜获胜！' : '惜败，对手更快一步'
})

const resultSubtitle = computed(() => {
  if (!currentMatch.value) return ''
  if (!currentMatch.value.winner_id) return '双方实力接近，继续努力冲击排行榜。'
  return isWinner.value ? '精彩发挥赢得胜利，保持势头再下一城。' : '总结经验，再战下一局。'
})

const startRandomMatch = async () => {
  try {
    const response = await pkAPI.randomMatch(matchSettings)
    currentMatch.value = response.match

    if (currentMatch.value.status === 'ongoing') {
      await loadMatchWords()
    } else {
      pollMatchStatus()
    }
  } catch (error) {
    ElMessage.error('匹配失败')
  }
}

const pollMatchStatus = () => {
  if (pollTimer.value) {
    clearInterval(pollTimer.value)
    pollTimer.value = null
  }
  pollTimer.value = setInterval(async () => {
    try {
      const response = await pkAPI.getMatch(currentMatch.value.id)
      currentMatch.value = response.match

      if (currentMatch.value.status === 'ongoing') {
        clearInterval(pollTimer.value)
        pollTimer.value = null
        await loadMatchWords()
      }
    } catch (error) {
      if (pollTimer.value) {
        clearInterval(pollTimer.value)
        pollTimer.value = null
      }
    }
  }, 2000)
}

const loadMatchWords = async () => {
  try {
    const response = await pkAPI.getMatchWords(currentMatch.value.id)
    words.value = response.words
    optionSets.value = createOptionSets(response.words)
    currentQuestionIndex.value = 0
    selectedOption.value = null
    userAnswers.value = []
  } catch (error) {
    ElMessage.error('加载单词失败')
  }
}

const selectOption = (index) => {
  selectedOption.value = index
}

const submitAnswer = async () => {
  if (selectedOption.value === null || !currentWord.value) return

  const chosen = options.value[selectedOption.value]
  const isCorrect = chosen === currentWord.value.definition

  try {
    await pkAPI.submitAnswer(currentMatch.value.id, {
      word_id: currentWord.value.id,
      is_correct: isCorrect,
      time_spent: 0,
      user_answer: chosen
    })

    userAnswers.value.push({
      word_id: currentWord.value.id,
      is_correct: isCorrect,
      is_challenger: true
    })

    if (currentQuestionIndex.value < totalQuestions.value - 1) {
      currentQuestionIndex.value += 1
      selectedOption.value = null
    } else {
      await finishMatch()
    }
  } catch (error) {
    ElMessage.error('提交失败')
  }
}

const finishMatch = async () => {
  try {
    const response = await pkAPI.finishMatch(currentMatch.value.id)
    currentMatch.value = response.match
    challengerScore.value = response.challenger_score
    opponentScore.value = response.opponent_score
    // 更新用户胜场数
    if (currentMatch.value.winner_id === userStore.user?.id) {
      userStore.user.total_pk_wins += 1
    }
  } catch (error) {
    ElMessage.error('结束对战失败')
  }
}

const cancelMatch = () => {
  if (pollTimer.value) {
    clearInterval(pollTimer.value)
    pollTimer.value = null
  }
  resetMatch()
}

const resetMatch = () => {
  currentMatch.value = null
  words.value = []
  optionSets.value = {}
  currentQuestionIndex.value = 0
  selectedOption.value = null
  userAnswers.value = []
  challengerScore.value = 0
  opponentScore.value = 0
}

const loadLeaderboard = async () => {
  try {
    const response = await pkAPI.getLeaderboard({ limit: 10 })
    leaderboard.value = response.leaderboard
  } catch (error) {
    console.error('Failed to load leaderboard:', error)
  }
}

onMounted(() => {
  loadLeaderboard()
})

onBeforeUnmount(() => {
  if (pollTimer.value) {
    clearInterval(pollTimer.value)
  }
})
</script>

<style scoped>
.pk-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(118, 75, 162, 0.08), rgba(102, 126, 234, 0.04));
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.pk-hero {
  position: relative;
  overflow: hidden;
  padding: 48px 0;
}

.hero-layer {
  position: absolute;
  inset: 0;
  opacity: 0.85;
}

.hero-layer--primary {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.16), rgba(118, 75, 162, 0.22));
}

.hero-layer--accent {
  background: radial-gradient(circle at 18% 24%, rgba(59, 130, 246, 0.22), transparent 58%);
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

.hero-intro {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 540px;
}

.hero-eyebrow {
  text-transform: uppercase;
  letter-spacing: 2px;
  font-size: 13px;
  color: #6366f1;
  font-weight: 600;
}

.hero-title {
  margin: 0;
  font-size: clamp(32px, 4.2vw, 44px);
  color: #0f172a;
  line-height: 1.2;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  line-height: 1.6;
}

.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hero-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.92);
  color: #4338ca;
  font-size: 13px;
  font-weight: 600;
  box-shadow: 0 18px 32px rgba(15, 23, 42, 0.14);
}

.hero-tag--alt {
  background: rgba(16, 185, 129, 0.12);
  color: #047857;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px 32px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.94);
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

.pk-main {
  width: min(100%, var(--content-max-width));
  margin: 0 auto 56px;
  padding: 0 clamp(20px, 5vw, 40px);
}

.pk-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.9fr);
  gap: 28px;
  align-items: start;
}

.pk-card,
.side-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(102, 126, 234, 0.16);
}

.match-card {
  padding: 26px 28px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.mode-state {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.mode-header h2 {
  margin: 0;
  font-size: 24px;
  color: #0f172a;
}

.mode-header p {
  margin: 6px 0 0;
  color: #64748b;
}

.mode-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 18px;
}

.mode-item {
  padding: 28px 24px;
  border-radius: 22px;
  background: rgba(248, 250, 255, 0.95);
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.1);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: flex-start;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.mode-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 18px 36px rgba(59, 130, 246, 0.18);
}

.mode-icon {
  width: 52px;
  height: 52px;
  border-radius: 16px;
  background: rgba(79, 70, 229, 0.12);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #4338ca;
  font-size: 24px;
}

.mode-item h3 {
  margin: 0;
  font-size: 20px;
  color: #0f172a;
}

.mode-item p {
  margin: 0;
  color: #64748b;
  font-size: 14px;
}

.mode-settings h4 {
  margin: 0 0 12px;
  color: #0f172a;
  font-size: 16px;
}

.settings-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.waiting-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  text-align: center;
  padding: 40px 0;
  color: #475569;
}

.waiting-spinner {
  color: #6366f1;
}

.battle-state {
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.battle-scoreboard {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.player-card {
  display: flex;
  align-items: center;
  gap: 16px;
  background: rgba(248, 250, 255, 0.9);
  padding: 16px 20px;
  border-radius: 20px;
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.08);
}

.player-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.player-name {
  font-size: 15px;
  color: #334155;
  font-weight: 600;
}

.player-score {
  font-size: 22px;
  font-weight: 700;
  color: #2563eb;
}

.player-score.opponent {
  color: #f97316;
}

.battle-vs {
  font-size: 32px;
  font-weight: 700;
  color: #6366f1;
}

.question-meta {
  display: flex;
  flex-direction: column;
  gap: 12px;
  color: #64748b;
}

.word-display {
  text-align: center;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.word-label {
  font-size: 13px;
  letter-spacing: 2px;
  color: #94a3b8;
  text-transform: uppercase;
}

.word {
  margin: 0;
  font-size: clamp(36px, 6vw, 56px);
  font-weight: 700;
  color: #0f172a;
}

.option-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.option-button {
  height: auto;
  min-height: 64px;
  white-space: normal;
  line-height: 1.5;
  padding: 14px 18px;
}

.battle-actions {
  display: flex;
  justify-content: center;
}

.result-state {
  display: flex;
  flex-direction: column;
  gap: 24px;
  align-items: center;
  text-align: center;
}

.result-banner {
  width: 100%;
  padding: 26px 28px;
  border-radius: 24px;
  background: rgba(99, 102, 241, 0.12);
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: center;
  color: #4338ca;
}

.result-banner.is-win {
  background: rgba(34, 197, 94, 0.12);
  color: #047857;
}

.result-banner.is-draw {
  background: rgba(251, 191, 36, 0.12);
  color: #92400e;
}

.result-banner h2 {
  margin: 0;
  font-size: 24px;
}

.result-banner p {
  margin: 0;
  font-size: 14px;
  color: inherit;
}

.result-scores {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.result-card__item {
  background: rgba(248, 250, 255, 0.92);
  border-radius: 20px;
  padding: 18px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  box-shadow: inset 0 0 0 1px rgba(99, 102, 241, 0.08);
}

.result-card__item .score {
  font-size: 24px;
  font-weight: 700;
  color: #2563eb;
}

.result-card__item .score.opponent {
  color: #f97316;
}

.result-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  justify-content: center;
}

.pk-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.side-card {
  padding: 22px 24px;
}

.side-header {
  display: flex;
  flex-direction: column;
  gap: 4px;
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

.leaderboard-table {
  margin-top: 14px;
}

.tips-list {
  margin: 18px 0 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #475569;
  font-size: 14px;
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .pk-layout {
    grid-template-columns: 1fr;
  }

  .pk-sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .side-card {
    flex: 1 1 280px;
  }
}

@media (max-width: 768px) {
  .pk-hero {
    padding: 36px 0;
  }

  .match-card {
    padding: 22px;
  }

  .battle-scoreboard {
    flex-direction: column;
  }

  .battle-vs {
    display: none;
  }

  .option-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .hero-tag {
    width: 100%;
    justify-content: center;
  }

  .side-card {
    padding: 20px;
  }

  .result-card__item {
    padding: 16px;
  }
}
</style>

