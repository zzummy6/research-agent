import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse, AxiosError } from 'axios'

const baseURL = (import.meta.env.VITE_API_BASE_URL as string) || 'http://localhost:8000'

const instance: AxiosInstance = axios.create({
  baseURL,
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

instance.interceptors.request.use(
  (config) => {
    // 可以在这里添加认证令牌等
    // config.headers.Authorization = `Bearer ${token}`
    return config
  },
  (error: AxiosError) => {
    return Promise.reject(error)
  }
)

instance.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error: AxiosError) => {
    if (error.response) {
      const message = (error.response.data as any)?.detail || error.message || 'Request failed'
      return Promise.reject(new Error(message))
    }
    return Promise.reject(error)
  }
)

export const request = instance

export default request
