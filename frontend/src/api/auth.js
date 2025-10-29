import axios from './axios'

export const authAPI = {
  // 用户注册
  register(data) {
    return axios.post('/auth/register', data)
  },
  
  // 用户登录
  login(data) {
    return axios.post('/auth/login', data)
  },
  
  // 获取用户信息
  getProfile() {
    return axios.get('/auth/profile')
  },
  
  // 更新用户信息
  updateProfile(data) {
    return axios.put('/auth/profile', data)
  },
  
  // 修改密码
  changePassword(data) {
    return axios.post('/auth/change-password', data)
  }
}

