// 使用 Vite 的环境变量，开发环境默认使用 localhost，生产环境使用相对路径
const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api'

export async function request(endpoint, options = {}) {
  const token = localStorage.getItem('token')
  const headers = {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` }),
    ...options.headers
  }
  const response = await fetch(`${API_BASE}${endpoint}`, { ...options, headers })
  
  if (response.status === 401) {
    localStorage.removeItem('token')
    window.location.href = '/'
    throw new Error('登录已过期，请重新登录')
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail || `请求失败: ${response.status}`)
  }
  return response.json()
}