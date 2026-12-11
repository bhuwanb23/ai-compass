import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import {
  ArrowLeft,
  ArrowRight,
  BadgeCheck,
  Info,
  ShieldAlert,
  ShieldQuestion,
  Sparkles,
} from 'lucide-react'
import { ASSESSMENT_CONFIG, CONFIDENCE_LABELS } from '@/lib/constants'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'

function confidenceLabel(confidence) {
  return CONFIDENCE_LABELS[confidence] || 'No assessment'
}

function assessmentConfig(value) {
  return ASSESSMENT_CONFIG[value] || ASSESSMENT_CONFIG.insufficient_evidence
}

function formatPercent(value) {
  const numeric = Number(value)
  if (!Number.isFinite(numeric)) return null
  return Math.round(Math.min(1, Math.max(0, numeric)) * 100)
}

function SourceTags({ sources }) {
  if (!Array.isArray(sources) || sources.length === 0) {
    return <p className="muted-copy">No source links were included in this record.</p>
  }

  return (
    <ul className="source-tags">
      {sources.map((source, index) => {
        const text = String(source)
        const url = text.match(/https?:\/\/\S+/)?.[0]?.replace(/[).,;]+$/, '')
        const label = url ? text.replace(url, '').replace(/[—–-]\s*$/, '').trim() : text
        return (
          <li key={`${text}-${index}`}>
            {url ? (
              <a href={url} target="_blank" rel="noreferrer" className="source-tag">
                <span>{label || 'Open source'}</span>
                <ArrowRight size={13} aria-hidden="true" />
              </a>
            ) : (
              <span className="source-tag">{text}</span>
            )}
          </li>
        )
      })}
    </ul>
  )
}

function DatabaseMatch({ match }) {
  if (!match?.found) {
    return (
      <div className="database-empty">
        <ShieldQuestion size={18} aria-hidden="true" />
        <span>Not found in the evidence database.</span>
      </div>
    )
  }

  const isHistoricalRisk = match.match_type === 'scam'
  const isIdentityMatch = match.match_type === 'legit'
  const score = Number.isFinite(Number(match.match_score))
    ? Math.round(Number(match.match_score))
    : null

  return (
    <div className="match-details">
      <div className="match-details__title-row">
        <div>
          <p className="match-overline">{isHistoricalRisk ? 'HISTORICAL RECORD' : 'OFFICIAL IDENTITY'}</p>
          <h3>{match.match_name}</h3>
        </div>
        {score !== null && (
          <Tooltip>
            <TooltipTrigger asChild>
              <span className="match-score" tabIndex={0} aria-label={`Name match ${score} out of 100`}>
                <BadgeCheck size={15} aria-hidden="true" />
                Name match {score}/100
              </span>
            </TooltipTrigger>
            <TooltipContent>
              Fuzzy name similarity only — not a safety, privacy, or risk score.
            </TooltipContent>
          </Tooltip>
        )}
      </div>

      <div className="match-status-row">
        <Badge variant="outline" className={isHistoricalRisk ? 'badge-risk' : 'badge-identity'}>
          {match.group_type || (isHistoricalRisk ? 'known_scams' : 'known_legit')}
        </Badge>
        <span className="match-risk-status">
          Risk status: <strong>{match.risk_status || (isHistoricalRisk ? 'unknown' : 'not assessed')}</strong>
        </span>
      </div>

      {Array.isArray(match.evidence_sources) && match.evidence_sources.length > 0 && (
        <div className="evidence-subsection">
          <h4>Evidence sources</h4>
          <SourceTags sources={match.evidence_sources} />
        </div>
      )}

      {isHistoricalRisk && Array.isArray(match.scam_types) && match.scam_types.length > 0 && (
        <div className="evidence-subsection">
          <h4>Recorded pattern categories</h4>
          <div className="tag-row">
            {match.scam_types.map((type) => (
              <Badge className="pattern-tag" key={type} variant="secondary">{type}</Badge>
            ))}
          </div>
        </div>
      )}

      {match.notes && <p className="match-notes">{match.notes}</p>}
      {isIdentityMatch && (
        <p className="identity-caveat">
          An official identity match is not a safety, privacy, or quality certification.
        </p>
      )}
      {isHistoricalRisk && (
        <p className="historical-caveat">
          This is a dated report. It does not establish the current status of a similarly named app.
        </p>
      )}
    </div>
  )
}

function PrivacySection({ profile }) {
  if (!profile?.found) {
    return <p className="muted-copy">No privacy profile is recorded for this name in the Privacy DB.</p>
  }

  const rows = [
    ['Training use', profile.training_use],
    ['Retention', profile.retention],
    ['Third-party processing', profile.third_party_processing],
  ]

  return (
    <div className="match-details">
      <div className="match-details__title-row">
        <div>
          <p className="match-overline">SOURCE-BACKED PROFILE</p>
          <h3>{profile.match_name}</h3>
          {profile.vendor && <p className="muted-copy">{profile.vendor}</p>}
        </div>
        {Number.isFinite(Number(profile.match_score)) && (
          <span className="match-score" tabIndex={0} aria-label={`Name match ${Math.round(profile.match_score)} out of 100`}>
            <BadgeCheck size={15} aria-hidden="true" />
            Name match {Math.round(profile.match_score)}/100
          </span>
        )}
      </div>

      {profile.product_surface && <p className="match-notes">Surface: {profile.product_surface}</p>}
      {profile.plan_scope && <p className="match-notes">Plan scope: {profile.plan_scope}</p>}

      {rows.map(([label, section]) => section && (
        <div className="evidence-subsection" key={label}>
          <h4>{label}: <strong>{section.status}</strong></h4>
          {section.summary && <p className="match-notes">{section.summary}</p>}
        </div>
      ))}

      {Array.isArray(profile.controls) && profile.controls.length > 0 && (
        <div className="evidence-subsection">
          <h4>User controls</h4>
          <ul className="signal-list">
            {profile.controls.map((control, index) => (
              <li key={`${control}-${index}`}>{control}</li>
            ))}
          </ul>
        </div>
      )}

      {Array.isArray(profile.data_types) && profile.data_types.length > 0 && (
        <div className="evidence-subsection">
          <h4>Data types in scope</h4>
          <div className="tag-row">
            {profile.data_types.map((type) => (
              <Badge className="pattern-tag" key={type} variant="secondary">{type}</Badge>
            ))}
          </div>
        </div>
      )}

      {profile.source_url && (
        <p className="match-notes">
          Source:{' '}
          <a href={profile.source_url} target="_blank" rel="noreferrer">
            {profile.source_title || profile.source_url}
          </a>
          {profile.checked_at ? ` (checked ${profile.checked_at})` : ''}
        </p>
      )}
      {profile.notes && <p className="match-notes">{profile.notes}</p>}
      <p className="identity-caveat">
        This profile is a dated, source-backed snapshot for the stated plan/surface.
        It is not a safety rating or privacy certification, and current behavior may differ.
      </p>
    </div>
  )
}

function SignalCard({ title, signal, missingText, valueName, children }) {
  const status = signal?.status || 'unavailable'
  return (
    <Card className="signal-card">
      <CardHeader className="signal-card__header">
        <div>
          <CardTitle>{title}</CardTitle>
          <span className={`signal-status signal-status--${status}`}>
            {status.replaceAll('_', ' ')}
          </span>
        </div>
        <span className="signal-provenance">
          {signal?.input_provenance?.source === 'user_request'
            ? `Input: ${signal.input_provenance.fields.join(', ')}`
            : 'Input not supplied'}
        </span>
      </CardHeader>
      <CardContent className="signal-card__content">
        {status === 'insufficient_input' ? (
          <p className="muted-copy">{missingText}</p>
        ) : status === 'unavailable' ? (
          <p className="muted-copy">This heuristic signal is unavailable.</p>
        ) : status !== 'computed' ? (
          <p className="muted-copy">Signal status: {status}</p>
        ) : (
          children
        )}
        {signal?.method_note && <p className="signal-method-note">{signal.method_note}</p>}
        {valueName && <span className="sr-only">{valueName}</span>}
      </CardContent>
    </Card>
  )
}

function HeuristicSignals({ signals = {} }) {
  const buzzword = signals.buzzword_density || {}
  const buzzwordPercent = formatPercent(buzzword.value)
  const pricing = signals.pricing_dark_patterns || {}
  const pricingPrompts = pricing.review_prompts || pricing.patterns_found || []
  const pricingCount = pricing.review_prompt_count ?? pricing.count
  const permissions = signals.permission_anomaly || {}
  const permissionValue = permissions.value ?? permissions.score
  const permissionPercent = formatPercent(permissionValue)
  const permissionFlags = permissions.review_flags || permissions.unexpected_permissions || []

  return (
    <div className="signal-stack">
      <SignalCard
        title="Buzzword Density"
        signal={buzzword}
        missingText="No description provided."
        valueName="Normalized lexical heuristic value"
      >
        {buzzwordPercent === null ? (
          <p className="muted-copy">No usable heuristic value was returned.</p>
        ) : (
          <>
            <div className="signal-meter-copy">
              <span>Heuristic index</span>
              <strong>{buzzwordPercent}/100</strong>
            </div>
            <Progress value={buzzwordPercent} aria-label={`Buzzword heuristic index ${buzzwordPercent} out of 100`} />
            <p className="signal-disclaimer">
              Normalized lexical heuristic — not a probability or literal share of words.
            </p>
          </>
        )}
      </SignalCard>

      <SignalCard
        title="Pricing Text Signals"
        signal={pricing}
        missingText="No pricing text provided."
        valueName="Pricing review prompts"
      >
        {pricingCount === 0 ? (
          <p className="signal-positive">No review prompts returned for this text.</p>
        ) : pricingPrompts.length > 0 ? (
          <ul className="signal-list">
            {pricingPrompts.map((prompt, index) => (
              <li key={`${prompt}-${index}`}><span aria-hidden="true">⚠️</span>{prompt}</li>
            ))}
          </ul>
        ) : (
          <p className="muted-copy">No review prompts were returned.</p>
        )}
        <p className="signal-disclaimer">These prompts are not findings of misconduct.</p>
      </SignalCard>

      <SignalCard
        title="Permission Anomaly"
        signal={permissions}
        missingText="No permissions provided."
        valueName="Permission review ratio"
      >
        {permissionPercent === null ? (
          <p className="muted-copy">No usable heuristic value was returned.</p>
        ) : permissionPercent === 0 ? (
          <p className="signal-positive">No permissions were flagged by the heuristic.</p>
        ) : (
          <>
            <div className="signal-meter-copy">
              <span>Supplied permissions flagged for review</span>
              <strong>{permissionPercent}%</strong>
            </div>
            <Progress value={permissionPercent} aria-label={`${permissionPercent}% permission review ratio`} />
            {permissionFlags.length > 0 && (
              <ul className="signal-list">
                {permissionFlags.map((flag, index) => (
                  <li key={`${flag}-${index}`}><span aria-hidden="true">⚠️</span>{flag}</li>
                ))}
              </ul>
            )}
          </>
        )}
        <p className="signal-disclaimer">A category-baseline review ratio, not a probability or abuse finding.</p>
      </SignalCard>
    </div>
  )
}

export default function Verdict() {
  const location = useLocation()
  const result = location.state?.verdict
  const [explanationMode, setExplanationMode] = useState('plain')

  if (!result) {
    return (
      <section className="empty-page">
        <div className="empty-page__icon"><ShieldQuestion size={24} /></div>
        <p className="eyebrow">NO STORED RESULT</p>
        <h1>No result to display.</h1>
        <p className="muted-copy">Run a lookup from the home page to see its evidence and signals.</p>
        <Button asChild variant="outline">
          <Link to="/"><ArrowLeft size={16} /> Return to home</Link>
        </Button>
      </section>
    )
  }

  const assessment = result.overall_assessment || {}
  const config = assessmentConfig(assessment.value)
  const explanation = result.explanation || {}
  const activeExplanation = explanation[explanationMode] || {}
  const match = result.trust_db_match || { found: false }
  const privacy = result.privacy_profile || { found: false }

  return (
    <div className="verdict-page">
      <div className="page-topline">
        <Link to="/" className="back-link"><ArrowLeft size={15} /> New lookup</Link>
        <span className="page-context"><Sparkles size={14} /> Evidence summary</span>
      </div>

      <div className="verdict-grid">
        <div className="verdict-main-column">
          <Card className={`verdict-hero verdict-hero--${config.tone}`}>
            <CardContent className="verdict-hero__content">
              <p className="section-kicker">ASSESSMENT</p>
              <h1>{result.query || 'AI tool'}</h1>
              <Badge className={`assessment-badge ${config.badgeClass}`} variant="outline">
                <span aria-hidden="true">{config.emoji}</span>
                {config.label}
              </Badge>
              <p className="confidence-label">{confidenceLabel(assessment.confidence)}</p>
              <p className="assessment-note">{assessment.note}</p>
              {assessment.value === 'documented_legitimate' && (
                <div className="identity-caveat">
                  Product identity only. Risk, safety, and privacy have not been assessed.
                </div>
              )}
              {assessment.value === 'documented_risk' && (
                <div className="historical-caveat">
                  Historical evidence only; current app status remains unknown.
                </div>
              )}
              <div className="signal-counts" aria-label="Signal computation counts">
                <span><strong>{assessment.signals_computed ?? 0}</strong> signals computed</span>
                <span><strong>{assessment.signals_missing ?? 0}</strong> missing or unavailable</span>
              </div>
            </CardContent>
          </Card>

          <Card className="content-card">
            <CardHeader className="content-card__header">
              <div>
                <p className="section-kicker">TRUST DATABASE</p>
                <CardTitle>Database Match</CardTitle>
              </div>
              {match.found && (
                <Badge variant="outline" className={match.match_type === 'scam' ? 'badge-risk' : 'badge-identity'}>
                  {match.match_type === 'scam' ? 'Historical record' : 'Identity record'}
                </Badge>
              )}
            </CardHeader>
            <CardContent>
              <DatabaseMatch match={match} />
            </CardContent>
          </Card>

          <Card className="content-card">
            <CardHeader className="content-card__header">
              <div>
                <p className="section-kicker">PRIVACY DATABASE</p>
                <CardTitle>Privacy Profile</CardTitle>
              </div>
              {privacy.found && (
                <Badge variant="outline" className="badge-identity">Source-backed profile</Badge>
              )}
            </CardHeader>
            <CardContent>
              <PrivacySection profile={privacy} />
            </CardContent>
          </Card>

          <Card className="content-card explanation-card">
            <CardHeader className="content-card__header">
              <div>
                <p className="section-kicker">PLAIN LANGUAGE OR DETAILS</p>
                <CardTitle>Explanation</CardTitle>
              </div>
              <Info className="explanation-card__icon" size={18} aria-hidden="true" />
            </CardHeader>
            <CardContent>
              <Tabs value={explanationMode} onValueChange={setExplanationMode}>
                <TabsList className="explanation-tabs">
                  <TabsTrigger value="plain">Plain English</TabsTrigger>
                  <TabsTrigger value="technical">Technical</TabsTrigger>
                </TabsList>
                <TabsContent value="plain" className="explanation-copy">
                  {explanation.plain?.text || 'No explanation was returned.'}
                </TabsContent>
                <TabsContent value="technical" className="explanation-copy explanation-copy--technical">
                  {explanation.technical?.text || 'No technical explanation was returned.'}
                </TabsContent>
              </Tabs>
              <p className="explanation-source">
                {activeExplanation.source === 'llm'
                  ? 'Generated by Gemini 2.0 Flash'
                  : 'Generated from signal data'}
              </p>
            </CardContent>
          </Card>
        </div>

        <aside className="verdict-side-column" aria-label="Signal details">
          <div className="signal-heading">
            <div>
              <p className="section-kicker">SUPPLIED INPUTS</p>
              <h2>Heuristic Signals</h2>
            </div>
            <Tooltip>
              <TooltipTrigger asChild>
                <button type="button" className="tooltip-button" aria-label="About heuristic signals">
                  <Info size={17} />
                </button>
              </TooltipTrigger>
              <TooltipContent side="left">
                These are unvalidated heuristics, not findings. They are computed from text you provide.
              </TooltipContent>
            </Tooltip>
          </div>
          <HeuristicSignals signals={result.rust_signals} />

          <details className="not-assessed-card">
            <summary>
              <span><ShieldAlert size={17} /> What&apos;s not assessed yet</span>
              <span className="not-assessed-card__toggle">+</span>
            </summary>
            <ul>
              <li><strong>ML Classifier</strong> — requires labeled training data not yet available.</li>
              <li><strong>Wrapper Detection</strong> — semantic similarity matching is not implemented.</li>
            </ul>
            <p>No model probability or wrapper similarity is computed.</p>
          </details>
        </aside>
      </div>

      <div className="verdict-actions">
        <Button asChild variant="outline">
          <Link to="/"><ArrowLeft size={16} /> Check another app</Link>
        </Button>
        <Button asChild>
          <Link to="/compare">Compare tools <ArrowRight size={16} /></Link>
        </Button>
      </div>
    </div>
  )
}
