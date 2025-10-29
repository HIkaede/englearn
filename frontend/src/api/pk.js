import axios from './axios'

export const pkAPI = {
  // 创建PK对战
  createMatch(data) {
    return axios.post('/pk/create', data)
  },
  
  // 加入PK对战
  joinMatch(matchId) {
    return axios.post(`/pk/join/${matchId}`)
  },
  
  // 随机匹配
  randomMatch(data) {
    return axios.post('/pk/random', data)
  },
  
  // 获取对战详情
  getMatch(matchId) {
    return axios.get(`/pk/${matchId}`)
  },
  
  // 获取对战单词
  getMatchWords(matchId) {
    return axios.get(`/pk/${matchId}/words`)
  },
  
  // 提交答案
  submitAnswer(matchId, data) {
    return axios.post(`/pk/${matchId}/submit`, data)
  },
  
  // 结束对战
  finishMatch(matchId) {
    return axios.post(`/pk/${matchId}/finish`)
  },
  
  // 获取对战历史
  getMatchHistory(params) {
    return axios.get('/pk/history', { params })
  },
  
  // 获取排行榜
  getLeaderboard(params) {
    return axios.get('/pk/leaderboard', { params })
  }
}

