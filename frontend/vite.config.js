import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
    plugins: [react()],
    server: {
        port: 3000,
        proxy: {
            '/api': {
                target: process.env.VITE_PROXY_API_URL || 'http://127.0.0.1:8080',
                changeOrigin: true,
            },
            '/ai': {
                target: process.env.VITE_PROXY_AI_URL || 'http://127.0.0.1:8000',
                changeOrigin: true,
                rewrite: (path) => path.replace(/^\/ai/, '')
            }
        }
    }
})