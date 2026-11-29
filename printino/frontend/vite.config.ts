import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // The 3D preview is lazy-loaded; pre-bundle its deps so the first preview does not trigger
  // a dev-server re-optimisation and full page reload mid-session.
  optimizeDeps: {
    include: [
      'three',
      'three/addons/loaders/STLLoader.js',
      '@react-three/fiber',
      '@react-three/drei',
    ],
  },
  server: {
    // Forward API calls to the FastAPI dev server (uv run fastapi dev printino/backend/main.py).
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
