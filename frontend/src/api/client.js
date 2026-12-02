import axios from 'axios'
import { beginApiRequest } from './activity.js'

const configuredApiBase = (import.meta.env.VITE_API_BASE_URL || '').trim().replace(/\/+$/, '')
const isLoopbackTarget = /^https?:\/\/(localhost|127\.0\.0\.1|0\.0\.0\.0)(:\d+)?$/i.test(
  configuredApiBase,
)

// In development (and when the configured value is a local loopback URL), keep
// browser requests same-origin. Vite proxies /api to VITE_API_BASE_URL; the
// browser itself must never try to reach its own localhost.
const baseURL = import.meta.env.DEV || isLoopbackTarget ? '' : configuredApiBase

export const apiClient = axios.create({
  baseURL,
  timeout: 15_000,
  headers: { 'Content-Type': 'application/json' },
})

apiClient.interceptors.request.use((config) => {
  config.__aiCompassEndActivity = beginApiRequest()
  return config
})

function finishActivity(config) {
  const finish = config?.__aiCompassEndActivity
  if (typeof finish === 'function') {
    finish()
    delete config.__aiCompassEndActivity
  }
}

apiClient.interceptors.response.use(
  (response) => {
    finishActivity(response.config)
    return response
  },
  (error) => {
    finishActivity(error?.config)
    return Promise.reject(error)
  },
)

function toStructuredError(error) {
  const status = Number(error?.response?.status) || 0
  let message

  if (status === 0) {
    message = 'Could not reach the AI Compass server.'
  } else if (status === 422) {
    message = 'Please check your input and try again.'
  } else if (status === 500) {
    message = 'Server error. Please try again in a moment.'
  } else {
    const detail = error?.response?.data?.detail
    message =
      (typeof detail === 'string' && detail) ||
      error?.message ||
      'Something went wrong. Please try again.'
  }

  return { message, status, raw: error }
}

async function requestData(request) {
  try {
    const response = await request
    return response.data
  } catch (error) {
    throw toStructuredError(error)
  }
}

export async function getVerdict(payload) {
  return requestData(apiClient.post('/api/verdict', payload))
}

export async function getCompare(tools) {
  return requestData(apiClient.post('/api/compare', { tools }))
}

export async function getTrending() {
  return requestData(apiClient.get('/api/trending'))
}
