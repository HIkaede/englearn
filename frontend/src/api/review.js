import axios from './axios'

export const reviewAPI = {
  // 提交复习结果
  submitReview(data) {
    return axios.post('/review/submit', data)
  },
  
  // 获取复习计划
  getReviewSchedule() {
    return axios.get('/review/schedule')
  },
  
  // 获取今日复习任务
  getTodayReview() {
    return axios.get('/review/today')
  },
  
  // 获取复习历史
  getReviewHistory(params) {
    return axios.get('/review/history', { params })
  }
}

