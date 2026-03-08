import axios from 'axios'

const API = axios.create({
  baseURL: '/api',
})

export const authApi = {
  verifyCode: (code: string) => API.post('/auth/verify', { code }),
}

export const marketApi = {
  getFactors: () => API.get('/market/factors'),
  getPrices: () => API.get('/market/prices'),
  getNews: () => API.get('/market/news'),
}

export const chatApi = {
  sendMessage: (message: string, history: any[]) => 
    API.post('/chat/message', { message, history }, { responseType: 'text' }),
}
