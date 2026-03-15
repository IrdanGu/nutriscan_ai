import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 30000,
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message || 'Unknown error'
    return Promise.reject(new Error(message))
  }
)

export const scanImage = (file) => {
  const form = new FormData()
  form.append('file', file)
  return api.post('/api/v1/scan', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export const getScanHistory = (page = 1, pageSize = 10) =>
  api.get('/api/v1/scan/history', { params: { page, page_size: pageSize } })

export const getScan = (id) => api.get(`/api/v1/scan/history/${id}`)

export const deleteScan = (id) => api.delete(`/api/v1/scan/history/${id}`)

export const getAnalyticsSummary = () => api.get('/api/v1/analytics/summary')

export default api
