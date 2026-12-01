import axios from 'axios'

// Relative /api requests are proxied by Vite locally. Configure a full API URL
// only when the deployed frontend and backend use separate origins.
const baseURL = import.meta.env.VITE_API_BASE_URL || '/api'

export const apiClient = axios.create({
  baseURL,
  timeout: 10_000,
  headers: { 'Content-Type': 'application/json' },
})
