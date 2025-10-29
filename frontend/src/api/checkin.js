import axios from './axios'

export const checkinAPI = {
  // 每日打卡
  checkin(data) {
    return axios.post('/checkin/', data)
  },
  
  // 获取今日打卡状态
  getTodayCheckin() {
    return axios.get('/checkin/today')
  },
  
  // 获取打卡历史
  getCheckinHistory(params) {
    return axios.get('/checkin/history', { params })
  },
  
  // 获取打卡统计
  getCheckinStats() {
    return axios.get('/checkin/stats')
  },
  
  // 获取打卡日历
  getCheckinCalendar(year, month) {
    return axios.get(`/checkin/calendar/${year}/${month}`)
  }
}

