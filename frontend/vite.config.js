import { fileURLToPath, URL } from 'node:url'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig, loadEnv } from 'vite'

function normalizeApiTarget(apiBase) {
  const value = (apiBase || 'http://localhost:8000').trim()
  return value.replace(/\/api\/?$/i, '').replace(/\/+$/, '')
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const apiProxy = {
    '/api': {
      target: normalizeApiTarget(env.VITE_API_BASE_URL),
      changeOrigin: true,
    },
  }

  return {
    plugins: [react(), tailwindcss()],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url)),
      },
    },
    server: {
      host: '0.0.0.0',
      allowedHosts: ['.e2b.app'],
      proxy: apiProxy,
    },
    preview: {
      host: '0.0.0.0',
      allowedHosts: ['.e2b.app'],
      proxy: apiProxy,
    },
  }
})
