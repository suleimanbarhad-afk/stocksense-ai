
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    proxy: {
      '/stocks': {
        target: 'http://api:8000',
        changeOrigin: true,
      },
      '/models': {
        target: 'http://api:8000',
        changeOrigin: true,
      },
      '/admin': {
        target: 'http://api:8000',
        changeOrigin: true,
      },
      '/backtests': {
        target: 'http://api:8000',
        changeOrigin: true,
      },
      '/health': {
        target: 'http://api:8000',
        changeOrigin: true,
      },
    },
  },
})
