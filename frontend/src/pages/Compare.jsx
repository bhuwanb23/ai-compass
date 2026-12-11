import { useState } from 'react'
import { ArrowRight, Plus, Scale, Trash2 } from 'lucide-react'
import { getCompare } from '@/api/client'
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

function CompareSkeletons({ count }) {
  return (
    <div className="compare-results-grid" aria-label="Loading comparison">
      {Array.from({ length: count }, (_, index) => (
        <Card className="compare-card" key={index}>
          <CardHeader>
            <Skeleton className="skeleton-heading" />
          </CardHeader>
          <CardContent className="skeleton-list">
            <Skeleton className="skeleton-row" />
            <Skeleton className="skeleton-row" />
            <Skeleton className="skeleton-row skeleton-row--tall" />
          </CardContent>
        </Card>
      ))}
    </div>
  )
}

function MatchCard({ result }) {
  const match = result.trust_db_match || { found: false }
  const privacy = result.privacy_profile || { found: false }
  const privacyRows = [
    ['Training use', privacy.training_use],
    ['Retention', privacy.retention],
    ['Third-party processing', privacy.third_party_processing],
  ].filter(([, section]) => section)
  const type = match.match_type
  const isHistoricalRisk = type === 'scam'
  const isIdentityMatch = type === 'legit'

  return (
    <Card className="compare-card">
      <CardHeader className="compare-card__header">
        <CardTitle>{result.query}</CardTitle>
        <Badge
          variant="outline"
          className={
            isHistoricalRisk
              ? 'badge-risk'
              : isIdentityMatch
                ? 'badge-identity'
                : 'badge-unknown'
          }
        >
          {isHistoricalRisk
            ? 'Documented Risk · Historical'
            : isIdentityMatch
              ? 'Official Identity · Risk Unassessed'
              : 'Not in database'}
        </Badge>
      </CardHeader>
      <CardContent className="compare-card__content">
        {!match.found ? (
          <p className="muted-copy">No Trust DB name or alias match was found.</p>
        ) : (
          <>
            <p className="compare-match-name">Matched record: <strong>{match.match_name}</strong></p>
            <p className="match-risk-status">
              Risk status: <strong>{match.risk_status || (isHistoricalRisk ? 'unknown' : 'not assessed')}</strong>
            </p>
            {Array.isArray(match.evidence_sources) && match.evidence_sources.length > 0 && (
              <div className="compare-subsection">
                <h4>Evidence sources</h4>
                <ul className="compare-source-list">
                  {match.evidence_sources.map((source, index) => (
                    <li key={`${source}-${index}`}>{source}</li>
                  ))}
                </ul>
              </div>
            )}
            {isHistoricalRisk && Array.isArray(match.scam_types) && match.scam_types.length > 0 && (
              <div className="compare-subsection">
                <h4>Recorded pattern categories</h4>
                <div className="tag-row">
                  {match.scam_types.map((typeName) => (
                    <Badge className="pattern-tag" key={typeName} variant="secondary">{typeName}</Badge>
                  ))}
                </div>
              </div>
            )}
            {match.notes && <p className="match-notes">{match.notes}</p>}
            {isIdentityMatch && (
              <p className="identity-caveat">
                Product identity only. This is not a safety or privacy certification.
              </p>
            )}
            {isHistoricalRisk && (
              <p className="historical-caveat">
                Historical source-backed record; it does not establish current status.
              </p>
            )}
          </>
        )}
        <div className="compare-subsection">
          <h4>Privacy profile</h4>
          {!privacy.found ? (
            <p className="muted-copy">No privacy profile is recorded for this name.</p>
          ) : (
            <>
              <p className="compare-match-name">
                Matched profile: <strong>{privacy.match_name}</strong>
                {privacy.vendor ? ` (${privacy.vendor})` : ''}
              </p>
              {privacy.plan_scope && <p className="muted-copy">Plan scope: {privacy.plan_scope}</p>}
              {privacyRows.map(([label, section]) => (
                <p className="match-notes" key={label}>
                  <strong>{label} — {section.status}:</strong> {section.summary}
                </p>
              ))}
              {Array.isArray(privacy.controls) && privacy.controls.length > 0 && (
                <ul className="compare-source-list">
                  {privacy.controls.map((control, index) => (
                    <li key={`${control}-${index}`}>{control}</li>
                  ))}
                </ul>
              )}
              {privacy.source_url && (
                <p className="muted-copy">
                  Source:{' '}
                  <a href={privacy.source_url} target="_blank" rel="noreferrer">
                    {privacy.source_title || privacy.source_url}
                  </a>
                  {privacy.checked_at ? ` (checked ${privacy.checked_at})` : ''}
                </p>
              )}
              <p className="identity-caveat">
                Dated source-backed snapshot for the stated plan/surface — not a privacy certification.
              </p>
            </>
          )}
        </div>
      </CardContent>
    </Card>
  )
}

export default function Compare() {
  const [names, setNames] = useState(['', ''])
  const [hasThirdInput, setHasThirdInput] = useState(false)
  const [results, setResults] = useState(null)
  const [scope, setScope] = useState('')
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  function updateName(index, value) {
    setNames((current) => current.map((name, currentIndex) => currentIndex === index ? value : name))
  }

  function addThirdInput() {
    setNames((current) => [...current, ''])
    setHasThirdInput(true)
  }

  function removeThirdInput() {
    setNames((current) => current.slice(0, 2))
    setHasThirdInput(false)
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const requiredNames = names.slice(0, 2).map((name) => name.trim())
    const optionalThird = names[2]?.trim()
    const cleanNames = [...requiredNames, ...(optionalThird ? [optionalThird] : [])]
    if (requiredNames.some((name) => !name)) {
      setError('Enter both tool names before comparing.')
      return
    }
    if (new Set(cleanNames.map((name) => name.toLocaleLowerCase())).size !== cleanNames.length) {
      setError('Choose different names to compare.')
      return
    }

    setError('')
    setIsLoading(true)
    try {
      const response = await getCompare(cleanNames)
      setResults(Array.isArray(response.results) ? response.results : [])
      setScope(response.scope || 'Trust DB name/alias lookup only; no classifier score computed.')
    } catch (requestError) {
      setError(requestError?.message || 'Could not compare these tools. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="compare-page">
      <section className="page-intro">
        <div className="page-intro__icon"><Scale size={22} aria-hidden="true" /></div>
        <p className="section-kicker">SIDE-BY-SIDE LOOKUP</p>
        <h1>Compare AI Tools</h1>
        <p>Compare documented Trust DB and Privacy DB records only. No classifier or combined score is computed.</p>
      </section>

      <Card className="compare-form-card">
        <CardContent>
          <form onSubmit={handleSubmit}>
            <div className="compare-input-grid">
              {names.map((name, index) => (
                <label className="form-field" key={index}>
                  <span>Tool {index + 1} {index === 2 && <span>(optional)</span>}</span>
                  <Input
                    aria-label={`Tool ${index + 1} name`}
                    autoComplete="off"
                    maxLength={200}
                    onChange={(event) => updateName(index, event.target.value)}
                    placeholder={index === 0 ? 'e.g. Genie' : index === 1 ? 'e.g. Claude' : 'e.g. ChatGPT'}
                    required={index < 2}
                    value={name}
                  />
                </label>
              ))}
            </div>

            <div className="compare-form-actions">
              {!hasThirdInput ? (
                <Button disabled={names.length >= 3} onClick={addThirdInput} type="button" variant="ghost">
                  <Plus size={16} /> Add third tool
                </Button>
              ) : (
                <Button onClick={removeThirdInput} type="button" variant="ghost">
                  <Trash2 size={15} /> Remove third
                </Button>
              )}
              <Button disabled={isLoading} type="submit">
                {isLoading ? 'Comparing…' : 'Compare'}
                {!isLoading && <ArrowRight size={16} />}
              </Button>
            </div>
            {error && <p className="inline-error" role="alert">{error}</p>}
          </form>
        </CardContent>
      </Card>

      {isLoading && <CompareSkeletons count={names.length} />}

      {!isLoading && results && (
        <section className="compare-results" aria-live="polite">
          <div className="section-heading">
            <div>
              <p className="section-kicker">TRUST DATABASE RESULTS</p>
              <h2>Comparison</h2>
            </div>
            <Badge variant="outline">{results.length} tools</Badge>
          </div>
          {results.length > 0 ? (
            <div className="compare-results-grid">
              {results.map((result, index) => (
                <MatchCard key={`${result.query}-${index}`} result={result} />
              ))}
            </div>
          ) : (
            <p className="empty-copy empty-copy--large">No comparison results were returned.</p>
          )}
          <p className="compare-scope-note">{scope}</p>
        </section>
      )}
    </div>
  )
}
