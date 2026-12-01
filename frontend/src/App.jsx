import { Button } from '@/components/ui/button'
import './App.css'

function App() {
  return (
    <main className="app-shell">
      <section className="intro-card">
        <div className="compass-mark" aria-hidden="true">🧭</div>
        <p className="eyebrow">PHASE 0 · PROJECT BOOTSTRAP</p>
        <h1>AI Compass</h1>
        <p className="lede">The project scaffold is ready for the next build phases.</p>
        <p className="muted">The verdict, trust signals, and comparison experience will be added in later phases.</p>
        <Button variant="outline" disabled>Bootstrap complete · Phase 1 next</Button>
      </section>
    </main>
  )
}

export default App
