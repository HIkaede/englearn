<template>
  <div class="pk-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="pk-content">
      <!-- 匹配模式选择 -->
      <el-card v-if="!currentMatch" class="mode-card">
        <h2>选择对战模式</h2>
        <div class="modes">
          <div class="mode-item" @click="startRandomMatch">
            <el-icon size="60" color="#409EFF"><UserFilled /></el-icon>
            <h3>随机匹配</h3>
            <p>与随机对手进行对战</p>
          </div>
        </div>
        
        <div class="settings">
          <el-form :model="matchSettings" label-width="100px">
            <el-form-item label="单词数量">
              <el-select v-model="matchSettings.word_count">
                <el-option label="10个" :value="10"></el-option>
                <el-option label="20个" :value="20"></el-option>
                <el-option label="30个" :value="30"></el-option>
              </el-select>
            </el-form-item>
            <el-form-item label="时间限制">
              <el-select v-model="matchSettings.time_limit">
                <el-option label="3分钟" :value="180"></el-option>
                <el-option label="5分钟" :value="300"></el-option>
                <el-option label="10分钟" :value="600"></el-option>
              </el-select>
            </el-form-item>
          </el-form>
        </div>
      </el-card>

      <!-- 等待对手 -->
      <el-card v-else-if="currentMatch.status === 'waiting'" class="waiting-card">
        <div class="waiting-content">
          <el-icon class="is-loading" :size="60"><Loading /></el-icon>
          <h2>等待对手加入...</h2>
          <el-button type="danger" @click="cancelMatch">取消匹配</el-button>
        </div>
      </el-card>

      <!-- 对战中 -->
      <el-card v-else-if="currentMatch.status === 'ongoing' && currentWord" class="battle-card">
        <div class="battle-header">
          <div class="player-info">
            <el-avatar :src="currentMatch.challenger.avatar">
              {{ currentMatch.challenger.nickname?.[0] || 'C' }}
            </el-avatar>
            <span>{{ currentMatch.challenger.nickname }}</span>
            <el-tag type="success">{{ challengerScore }}</el-tag>
          </div>
          <div class="vs">VS</div>
          <div class="player-info">
            <el-avatar :src="currentMatch.opponent.avatar">
              {{ currentMatch.opponent.nickname?.[0] || 'O' }}
            </el-avatar>
            <span>{{ currentMatch.opponent.nickname }}</span>
            <el-tag type="danger">{{ opponentScore }}</el-tag>
          </div>
        </div>

        <div class="word-question">
          <div class="progress-info">
            <span>题目 {{ currentQuestionIndex + 1 }} / {{ totalQuestions }}</span>
            <el-progress
              :percentage="Math.round(((currentQuestionIndex + 1) / totalQuestions) * 100)"
              :show-text="false"
            />
          </div>

          <h1 class="word">{{ currentWord.word }}</h1>
          
          <div class="options">
            <el-button
              v-for="(option, index) in options"
              :key="index"
              :type="selectedOption === index ? 'primary' : ''"
              size="large"
              class="option-btn"
              @click="selectOption(index)"
            >
              {{ option }}
            </el-button>
          </div>

          <el-button
            type="primary"
            size="large"
            :disabled="selectedOption === null"
            @click="submitAnswer"
          >
            提交答案
          </el-button>
        </div>
      </el-card>

      <!-- 对战结果 -->
      <el-card v-else-if="currentMatch.status === 'finished'" class="result-card">
        <div class="result-content">
          <div v-if="currentMatch.winner_id" class="winner">
            <el-icon size="80" color="#67C23A"><Trophy /></el-icon>
            <h2>{{ isWinner ? '恭喜获胜！' : '再接再厉！' }}</h2>
          </div>
          <div v-else class="draw">
            <h2>平局！</h2>
          </div>

          <div class="scores">
            <div class="score-item">
              <span>{{ currentMatch.challenger.nickname }}</span>
              <span class="score">{{ challengerScore }}</span>
            </div>
            <div class="score-item">
              <span>{{ currentMatch.opponent.nickname }}</span>
              <span class="score">{{ opponentScore }}</span>
            </div>
          </div>

          <div class="actions">
            <el-button @click="currentMatch = null">再来一局</el-button>
            <el-button type="primary" @click="$router.push('/home')">返回首页</el-button>
          </div>
        </div>
      </el-card>

      <!-- 排行榜 -->
      <el-card class="leaderboard-card">
        <template #header>
          <span>排行榜</span>
        </template>
        <el-table :data="leaderboard" style="width: 100%">
          <el-table-column prop="rank" label="排名" width="80">
            <template #default="{ row }">
              <el-tag v-if="row.rank <= 3" :type="['', 'warning', 'info'][row.rank - 1]">
                {{ row.rank }}
              </el-tag>
              <span v-else>{{ row.rank }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="nickname" label="昵称"></el-table-column>
          <el-table-column prop="total_wins" label="胜场" width="100"></el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { pkAPI } from '@/api/pk'
import { ElMessage } from 'element-plus'

const currentMatch = ref(null)
const matchSettings = reactive({
  word_count: 10,
  time_limit: 300
})

const words = ref([])
const currentQuestionIndex = ref(0)
const selectedOption = ref(null)
const userAnswers = ref([])
const leaderboard = ref([])

const currentWord = computed(() => words.value[currentQuestionIndex.value])
const totalQuestions = computed(() => words.value.length)
const challengerScore = computed(() => {
  return userAnswers.value.filter(a => a.is_correct && a.is_challenger).length
})
const opponentScore = computed(() => {
  return userAnswers.value.filter(a => a.is_correct && !a.is_challenger).length
})
const isWinner = computed(() => {
  // 假设当前用户是challenger
  return currentMatch.value?.winner_id === currentMatch.value?.challenger_id
})

// 生成选项（包括正确答案和干扰项）
const options = computed(() => {
  if (!currentWord.value) return []
  // 这里简化处理，实际应该从后端获取
  return [currentWord.value.definition, '干扰选项A', '干扰选项B', '干扰选项C']
    .sort(() => Math.random() - 0.5)
})

const startRandomMatch = async () => {
  try {
    const response = await pkAPI.randomMatch(matchSettings)
    currentMatch.value = response.match
    
    if (currentMatch.value.status === 'ongoing') {
      await loadMatchWords()
    } else {
      // 等待对手加入
      pollMatchStatus()
    }
  } catch (error) {
    ElMessage.error('匹配失败')
  }
}

const pollMatchStatus = () => {
  const interval = setInterval(async () => {
    try {
      const response = await pkAPI.getMatch(currentMatch.value.id)
      currentMatch.value = response.match
      
      if (currentMatch.value.status === 'ongoing') {
        clearInterval(interval)
        await loadMatchWords()
      }
    } catch (error) {
      clearInterval(interval)
    }
  }, 2000)
}

const loadMatchWords = async () => {
  try {
    const response = await pkAPI.getMatchWords(currentMatch.value.id)
    words.value = response.words
  } catch (error) {
    ElMessage.error('加载单词失败')
  }
}

const selectOption = (index) => {
  selectedOption.value = index
}

const submitAnswer = async () => {
  if (selectedOption.value === null) return
  
  const isCorrect = options.value[selectedOption.value] === currentWord.value.definition
  
  try {
    await pkAPI.submitAnswer(currentMatch.value.id, {
      word_id: currentWord.value.id,
      is_correct: isCorrect,
      time_spent: 0,
      user_answer: options.value[selectedOption.value]
    })
    
    userAnswers.value.push({
      word_id: currentWord.value.id,
      is_correct: isCorrect,
      is_challenger: true // 假设当前用户是challenger
    })
    
    if (currentQuestionIndex.value < totalQuestions.value - 1) {
      currentQuestionIndex.value++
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
  } catch (error) {
    ElMessage.error('结束对战失败')
  }
}

const cancelMatch = () => {
  currentMatch.value = null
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
</script>

<style scoped>
.pk-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 20px;
}

.back-btn {
  margin-bottom: 20px;
}

.pk-content {
  max-width: 1000px;
  margin: 0 auto;
}

.mode-card {
  margin-bottom: 20px;
  text-align: center;
}

.mode-card h2 {
  margin-bottom: 30px;
  color: #333;
}

.modes {
  display: flex;
  justify-content: center;
  gap: 30px;
  margin-bottom: 30px;
}

.mode-item {
  padding: 30px;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  min-width: 200px;
}

.mode-item:hover {
  border-color: #409EFF;
  transform: translateY(-5px);
  box-shadow: 0 5px 20px rgba(64, 158, 255, 0.2);
}

.mode-item h3 {
  margin: 15px 0 10px;
  color: #333;
}

.mode-item p {
  color: #666;
  font-size: 14px;
}

.settings {
  max-width: 400px;
  margin: 0 auto;
  text-align: left;
}

.waiting-card {
  text-align: center;
  padding: 50px;
}

.waiting-content h2 {
  margin: 30px 0;
  color: #333;
}

.battle-card {
  padding: 30px;
}

.battle-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 40px;
  padding-bottom: 20px;
  border-bottom: 2px solid #eee;
}

.player-info {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.vs {
  font-size: 32px;
  font-weight: bold;
  color: #409EFF;
}

.word-question {
  text-align: center;
}

.progress-info {
  margin-bottom: 30px;
}

.progress-info span {
  display: block;
  margin-bottom: 10px;
  color: #666;
}

.word {
  font-size: 48px;
  color: #333;
  margin: 40px 0;
}

.options {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  margin: 40px 0;
}

.option-btn {
  height: 60px;
  font-size: 16px;
}

.result-card {
  text-align: center;
  padding: 50px;
}

.winner h2, .draw h2 {
  margin: 20px 0;
  font-size: 32px;
  color: #333;
}

.scores {
  margin: 40px 0;
}

.score-item {
  display: flex;
  justify-content: space-between;
  padding: 15px;
  background: #f9f9f9;
  border-radius: 8px;
  margin-bottom: 10px;
}

.score {
  font-size: 24px;
  font-weight: bold;
  color: #409EFF;
}

.actions {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 30px;
}

.leaderboard-card {
  margin-top: 20px;
}
</style>

