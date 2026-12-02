import { createBrowserRouter, Link, RouterProvider } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import Layout from '@/components/Layout'

function NotFound() {
  return (
    <section className="empty-page">
      <p className="eyebrow">PAGE NOT FOUND</p>
      <h1>That route does not exist.</h1>
      <Button asChild>
        <Link to="/">Return home</Link>
      </Button>
    </section>
  )
}

const router = createBrowserRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      {
        index: true,
        lazy: async () => {
          const { default: Home } = await import('@/pages/Home')
          return { Component: Home }
        },
      },
      {
        path: 'verdict',
        lazy: async () => {
          const { default: Verdict } = await import('@/pages/Verdict')
          return { Component: Verdict }
        },
      },
      {
        path: 'compare',
        lazy: async () => {
          const { default: Compare } = await import('@/pages/Compare')
          return { Component: Compare }
        },
      },
      { path: '*', element: <NotFound /> },
    ],
  },
])

export default function App() {
  return <RouterProvider router={router} />
}
