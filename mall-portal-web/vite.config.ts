import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5180,
    proxy: {
      '/mall-portal': {
        target: 'http://localhost:8201',
        changeOrigin: true
      },

      '/mall-search': {
        target: 'http://localhost:8201',
        changeOrigin: true
      },
      '/mall-auth': {
        target: 'http://localhost:8201',
        changeOrigin: true
      }
    }
  }
})