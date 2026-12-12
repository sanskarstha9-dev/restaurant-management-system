import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // Send every /api request on to Django. The browser then only talks to one
    // address, so the login cookie works on the laptop and on phones, and
    // Django needs no extra CORS setup.
    proxy: {
      '/api': { target: 'http://127.0.0.1:8000' },
    },
  },
})
