import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  BookOpenCheck,
  ChevronDown,
  FlaskConical,
  Search,
  ShieldAlert,
  SlidersHorizontal,
} from 'lucide-react'
import { getTrending, getVerdict } from '@/api/client'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { Textarea } from '@/components/ui/textarea'

const HOW_IT_WORKS = [
  {
    icon: BookOpenCheck,
    title: 'Evidence Database',
    description: 'Checks against documented cases from published security research.',
  },
  {
    icon: SlidersHorizontal,
    title: 'Heuristic Signals',
    description: 'Analyses description language, pricing patterns, and permissions.',
  },
  {
    icon: FlaskConical,
    title: 'Honest Gaps',
    description: "Returns 'insufficient evidence' when inputs are missing. No invented scores.",
  },
]

function HowItWorksSkeleton() {
  return (
    <div className="how-grid" aria-label="Loading how it works">
      {HOW_IT_WORKS.map((item) => (
        <Card className="how-card" key={item.title}>
          <CardHeader>
            <Skeleton className="skeleton-icon" />
            <Skeleton className="skeleton-heading" />
          </CardHeader>
          <CardContent>
            <Skeleton className="skeleton-copy" />
            <Skeleton className="skeleton-copy skeleton-copy--short" />
          </CardContent>
        </Card>
      ))}
    </div>
  )
}

function TrendingSkeleton() {
  return (
    <div className="trending-grid" aria-label="Loading trending data">
      {[0, 1].map((column) => (
        <Card className="trending-card" key={column}>
          <CardHeader>
            <Skeleton className="skeleton-heading" />
          </CardHeader>
          <CardContent className="skeleton-list">
            {[0, 1, 2].map((row) => (
              <Skeleton className="skeleton-row" key={row} />
            ))}
          </CardContent>
        </Card>
      ))}
    </div>
  )
}

function HowItWorks() {
  return (
    <div className="how-grid">
      {HOW_IT_WORKS.map(({ icon: Icon, title, description }, index) => (
        <Card className="how-card" key={title}>
          <CardHeader className="how-card__header">
            <span className={`how-card__icon how-card__icon--${index + 1}`} aria-hidden="true">
              <Icon size={19} strokeWidth={1.8} />
            </span>
            <CardTitle>{title}</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="how-card__description">{description}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}

function SourceList({ risks }) {
  if (!risks.length) {
    return <p className="empty-copy">No documented risk records are available.</p>
  }

  return (
    <ul className="risk-list">
      {risks.map((risk) => (
        <li className="risk-list__item" key={risk.record_id || risk.app_name}>
          <div className="risk-list__topline">
            <strong>{risk.app_name || 'Unnamed historical record'}</strong>
            <Badge variant="destructive">Historical report</Badge>
          </div>
          <p className="risk-list__note">
            Current status: {risk.risk_status || 'unknown'} · historical evidence only
          </p>
        </li>
      ))}
    </ul>
  )
}

function TopModels({ data }) {
  const models = Array.isArray(data?.top_models) ? data.top_models : []
  if (!models.length) {
    return <p className="empty-copy">Arena leaderboard unavailable</p>
  }

  return (
    <ol className="model-list">
      {models.slice(0, 10).map((model, index) => (
        <li className="model-list__item" key={`${model.model}-${model.rank ?? index}`}>
          <span className="model-list__rank">{model.rank ?? index + 1}</span>
          <span className="model-list__name">
            {model.model}
            {(model.provider || model.vendor) && (
              <span className="muted-copy"> · {model.provider || model.vendor}</span>
            )}
          </span>
          <span className="model-list__score">
            {model.score == null ? 'ELO unavailable' : `ELO ${model.score}`}
          </span>
        </li>
      ))}
    </ol>
  )
}

function TrendingSections({ data, error }) {
  if (error) {
    return (
      <div className="trending-error" role="status">
        <ShieldAlert size={18} aria-hidden="true" />
        <span>Trending data unavailable. Core lookup still works.</span>
      </div>
    )
  }

  const risks = Array.isArray(data?.documented_risks) ? data.documented_risks : []

  return (
    <div className="trending-grid">
      <Card className="trending-card">
        <CardHeader className="section-card-header">
          <div>
            <p className="section-kicker">SOURCE-BACKED RECORDS</p>
            <CardTitle>Documented Risks</CardTitle>
          </div>
          {risks.length > 0 && <Badge variant="outline">{risks.length} records</Badge>}
        </CardHeader>
        <CardContent>
          <SourceList risks={risks} />
          <p className="scope-caption">
            Historical reports do not establish the current status of similarly named apps.
          </p>
        </CardContent>
      </Card>

      <Card className="trending-card">
        <CardHeader className="section-card-header">
          <div>
            <p className="section-kicker">
              {data?.top_models_snapshot_date ? 'DATED ARENA SNAPSHOT' : 'ARENA LEADERBOARD'}
            </p>
            <CardTitle>Top Models</CardTitle>
          </div>
          <Badge variant="outline">Arena</Badge>
        </CardHeader>
        <CardContent>
          <TopModels data={data} />
          <p className="scope-caption">
            {data?.top_models_snapshot_date
              ? `Current leaderboard unavailable upstream; showing Arena's dated snapshot (${data.top_models_snapshot_date}${data.top_models_last_updated ? `, upstream last updated ${data.top_models_last_updated}` : ''}).`
              : 'Rankings are shown only when current leaderboard rows are available.'}
          </p>
        </CardContent>
      </Card>
    </div>
  )
}

export default function Home() {
  const navigate = useNavigate()
  const [appName, setAppName] = useState('')
  const [description, setDescription] = useState('')
  const [pricing, setPricing] = useState('')
  const [permissions, setPermissions] = useState('')
  const [submitError, setSubmitError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [trending, setTrending] = useState(null)
  const [isTrendingLoading, setIsTrendingLoading] = useState(true)
  const [trendingError, setTrendingError] = useState(false)

  useEffect(() => {
    let isMounted = true

    async function loadTrending() {
      try {
        const result = await getTrending()
        if (isMounted) setTrending(result)
      } catch {
        if (isMounted) setTrendingError(true)
      } finally {
        if (isMounted) setIsTrendingLoading(false)
      }
    }

    loadTrending()
    return () => {
      isMounted = false
    }
  }, [])

  async function handleSubmit(event) {
    event.preventDefault()
    const cleanName = appName.trim()
    if (!cleanName) {
      setSubmitError('Enter an app or tool name to check.')
      return
    }

    setSubmitError('')
    setIsSubmitting(true)
    const permissionList = permissions
      .split(',')
      .map((permission) => permission.trim())
      .filter(Boolean)

    try {
      const result = await getVerdict({
        app_name: cleanName,
        description_text: description.trim() || null,
        pricing_text: pricing.trim() || null,
        app_category: 'ai_chat',
        permissions: permissionList,
      })
      navigate('/verdict', { state: { verdict: result } })
    } catch (error) {
      setSubmitError(error?.message || 'Could not check this tool. Please try again.')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="home-page">
      <section className="hero-section" aria-labelledby="home-title">
        <div className="hero-orb hero-orb--one" aria-hidden="true" />
        <div className="hero-orb hero-orb--two" aria-hidden="true" />
        <div className="hero-content">
          <div className="hero-eyebrow">
            <span className="status-dot" aria-hidden="true" />
            Evidence-first · No invented scores
          </div>
          <h1 id="home-title">Is this AI tool <span>legitimate?</span></h1>
          <p className="hero-subtitle">
            Check any AI app or model against documented evidence and heuristic signals.
          </p>

          <form className="search-panel" onSubmit={handleSubmit}>
            <div className="search-row">
              <div className="search-input-wrap">
                <Search size={19} aria-hidden="true" />
                <Input
                  aria-label="AI app or model name"
                  autoComplete="off"
                  maxLength={200}
                  onChange={(event) => setAppName(event.target.value)}
                  placeholder="App name, e.g. Genie, ChatGPT, AI Chat Pro…"
                  value={appName}
                  required
                />
              </div>
              <Button className="search-button" disabled={isSubmitting} type="submit">
                {isSubmitting ? 'Checking…' : 'Check'}
                {!isSubmitting && <ArrowRight size={16} aria-hidden="true" />}
              </Button>
            </div>

            <details className="detail-accordion">
              <summary>
                <span className="detail-accordion__label">
                  <SlidersHorizontal size={15} aria-hidden="true" />
                  Add more detail <span>(optional)</span>
                </span>
                <ChevronDown className="detail-accordion__chevron" size={17} aria-hidden="true" />
              </summary>
              <div className="detail-fields">
                <label className="form-field">
                  <span>Description text</span>
                  <Textarea
                    maxLength={30_000}
                    onChange={(event) => setDescription(event.target.value)}
                    placeholder="Paste a product description or app listing excerpt…"
                    rows={4}
                    value={description}
                  />
                </label>
                <label className="form-field">
                  <span>Pricing text</span>
                  <Textarea
                    maxLength={15_000}
                    onChange={(event) => setPricing(event.target.value)}
                    placeholder="Paste plan, trial, or renewal wording…"
                    rows={2}
                    value={pricing}
                  />
                </label>
                <label className="form-field">
                  <span>Permissions</span>
                  <Input
                    autoComplete="off"
                    maxLength={2_000}
                    onChange={(event) => setPermissions(event.target.value)}
                    placeholder="INTERNET, READ_CONTACTS…"
                    value={permissions}
                  />
                  <small>Comma-separated runtime permission names. App Privacy categories are different.</small>
                </label>
              </div>
            </details>
            {submitError && <p className="inline-error" role="alert">{submitError}</p>}
            <p className="search-footnote">
              Lookups are evidence references, not safety certifications or probabilities.
            </p>
          </form>
        </div>
      </section>

      <section className="content-section how-section" aria-labelledby="how-title">
        <div className="section-heading">
          <div>
            <p className="section-kicker">A CLEARER WAY TO CHECK</p>
            <h2 id="how-title">How it works</h2>
          </div>
          <span className="section-heading__aside">Three signals. No black-box verdict.</span>
        </div>
        {isTrendingLoading ? <HowItWorksSkeleton /> : <HowItWorks />}
      </section>

      <section className="content-section trending-section" aria-labelledby="trending-title">
        <div className="section-heading">
          <div>
            <p className="section-kicker">WHAT WE CAN DOCUMENT</p>
            <h2 id="trending-title">Trending & evidence</h2>
          </div>
          <span className="section-heading__aside">Live data may be unavailable</span>
        </div>
        {isTrendingLoading ? (
          <TrendingSkeleton />
        ) : (
          <TrendingSections data={trending} error={trendingError} />
        )}
      </section>
    </div>
  )
}
