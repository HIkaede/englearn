import axios from './axios'

export const wordsAPI = {
  // 获取单词列表
  getWords(params) {
    return axios.get('/words/', { params })
  },
  
  // 获取单词详情
  getWord(wordId) {
    return axios.get(`/words/${wordId}`)
  },
  
  // 创建单词
  createWord(data) {
    return axios.post('/words/', data)
  },
  
  // 更新单词
  updateWord(wordId, data) {
    return axios.put(`/words/${wordId}`, data)
  },
  
  // 删除单词
  deleteWord(wordId) {
    return axios.delete(`/words/${wordId}`)
  },
  
  // 添加例句
  addExample(wordId, data) {
    return axios.post(`/words/${wordId}/examples`, data)
  }
}

