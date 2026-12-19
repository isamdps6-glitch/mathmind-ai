import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { copyFile, mkdir } from 'node:fs/promises'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), {
    name: 'static-route-entrypoints',
    async closeBundle() {
      // Existing Render sites created outside a Blueprint may lack SPA rewrites.
      // Directory entry files keep direct links/reloads working in either setup.
      for (const route of ['tests','diagnostic','practice','progress','insights','research','study','review','lessons','question-bank']) {
        await mkdir(`dist/${route}`, { recursive: true })
        await copyFile('dist/index.html', `dist/${route}/index.html`)
      }
    },
  }],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 5173,
    open: false,
  },
  build: {
    rollupOptions: {
      output: { manualChunks: { charts: ['recharts'], react: ['react', 'react-dom', 'react-router-dom'] } },
    },
  },
})
