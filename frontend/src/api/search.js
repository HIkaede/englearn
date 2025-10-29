import axios from './axios'

export const searchAPI = {
  // 搜索单词
  searchWords(params) {
    return axios.get('/search/words', { params })
  },
  
  // 快速查词
  quickSearch(word) {
    return axios.get(`/search/words/${word}`)
  }
}

