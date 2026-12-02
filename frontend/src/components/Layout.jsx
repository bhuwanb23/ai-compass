import { useSyncExternalStore } from 'react'
import { NavLink, Outlet } from 'react-router-dom'
import { getApiActivitySnapshot, subscribeApiActivity } from '@/api/activity'
import { ApiLoadingContext, useApiLoading } from '@/components/ApiLoadingContext'
import { TooltipProvider } from '@/components/ui/tooltip'
import compassMark from '@/assets/compass-mark.png'

function GlobalProgress() {
  const isLoading = useApiLoading()
  if (!isLoading) return null

  return (
    <div className="global-progress" role="status" aria-label="Loading">
      <span className="global-progress__bar" />
      <span className="sr-only">Loading data</span>
    </div>
  )
}

function NavItem({ to, children }) {
  return (
    <NavLink
      to={to}
      end={to === '/'}
      className={({ isActive }) => `nav-link${isActive ? ' nav-link--active' : ''}`}
    >
      {children}
    </NavLink>
  )
}

export default function Layout() {
  const isLoading = useSyncExternalStore(
    subscribeApiActivity,
    getApiActivitySnapshot,
    () => false,
  )

  return (
    <ApiLoadingContext.Provider value={isLoading}>
      <TooltipProvider>
        <div className="app-frame">
          <header className="site-nav">
            <div className="site-nav__inner">
              <NavLink to="/" className="brand" aria-label="AI Compass home">
                <img className="brand__mark" src={compassMark} alt="" aria-hidden="true" />
                <span>AI Compass</span>
              </NavLink>
              <nav className="nav-links" aria-label="Main navigation">
                <NavItem to="/">Home</NavItem>
                <NavItem to="/compare">Compare</NavItem>
              </nav>
            </div>
            <GlobalProgress />
          </header>

          <main className="site-main">
            <div className="main-container">
              <Outlet />
            </div>
          </main>

          <footer className="site-footer">
            AI Compass — Evidence-first AI tool assessment prototype
          </footer>
        </div>
      </TooltipProvider>
    </ApiLoadingContext.Provider>
  )
}
