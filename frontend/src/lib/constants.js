export const ASSESSMENT_CONFIG = Object.freeze({
  documented_risk: {
    label: 'Documented Risk',
    emoji: '🔴',
    badgeClass: 'border-red-200 bg-red-50 text-red-800',
    tone: 'risk',
  },
  documented_legitimate: {
    label: 'Documented Legitimate',
    emoji: '🟢',
    badgeClass: 'border-emerald-200 bg-emerald-50 text-emerald-800',
    tone: 'identity',
  },
  signals_only: {
    label: 'Signals Only — No Database Match',
    emoji: '🟡',
    badgeClass: 'border-amber-200 bg-amber-50 text-amber-900',
    tone: 'signals',
  },
  insufficient_evidence: {
    label: 'Insufficient Evidence',
    emoji: '⚪',
    badgeClass: 'border-slate-200 bg-slate-100 text-slate-700',
    tone: 'unknown',
  },
})

export const CONFIDENCE_LABELS = Object.freeze({
  historical_record_match: 'Evidence-backed · historical record only',
  identity_match_only: 'Identity match only · risk unassessed',
  heuristic_only: 'Heuristic only',
  none: 'No assessment',
})

export const SAMPLE_QUERIES = ['Genie', 'Claude', 'ChatGPT', 'Unknown AI assistant']
