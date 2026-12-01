export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

// UI values are percentages. Backend settings use normalized 0.0–1.0 values.
export const RISK_THRESHOLDS = Object.freeze({ caution: 35, avoid: 65 })

export const VERDICT_CONFIG = Object.freeze({
  legit: {
    label: 'Looks Legitimate',
    emoji: '🟢',
    color: 'text-green-500',
    bg: 'bg-green-50',
    border: 'border-green-200',
  },
  caution: {
    label: 'Proceed with Caution',
    emoji: '🟡',
    color: 'text-yellow-600',
    bg: 'bg-yellow-50',
    border: 'border-yellow-200',
  },
  avoid: {
    label: 'Likely Scam / Fleeceware',
    emoji: '🔴',
    color: 'text-red-600',
    bg: 'bg-red-50',
    border: 'border-red-200',
  },
})

export const PRIVACY_CONFIG = Object.freeze({
  low: { emoji: '🟢', label: 'Lower known risk' },
  medium: { emoji: '🟡', label: 'Some concerns' },
  high: { emoji: '🔴', label: 'Higher known risk' },
})

export const SAMPLE_QUERIES = [
  'ChatGenie Pro',
  'Claude 3.5 Sonnet',
  'GPT-4o',
  'AI Chat - Ask Anything',
  'Gemini Advanced',
  'Ask AI - Smart Assistant',
]

export const HYPE_LABELS = Object.freeze({
  genuine: { emoji: '🔥', label: 'Measurable improvement' },
  marginal: { emoji: '♻️', label: 'Limited measured change' },
  unverified: { emoji: '⚠️', label: 'Not enough benchmark data' },
})
