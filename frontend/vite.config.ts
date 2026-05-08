import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
  ],
  server: {
    port: 5173,
    proxy: {
      // Forwards any request starting with /research to your Python backend
      '/research': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})