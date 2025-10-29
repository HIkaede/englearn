import axios from './axios'

export const learningAPI = {
  // 获取今日学习任务
  getTodayWords() {
    return axios.get('/learning/today')
  },
  
  // 学习新单词
  learnWord(data) {
    return axios.post('/learning/learn', data)
  },
  
  // 获取学习记录
  getLearningRecords(params) {
    return axios.get('/learning/records', { params })
  },
  
  // 获取学习统计
  getLearningStats() {
    return axios.get('/learning/stats')
  }
}

