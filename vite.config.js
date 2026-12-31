import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  // 部署子路径可配：构建时设 VITE_BASE=/ 即部署在域名根路径，
  // 默认 '/pv-climate-simulation-/'（子路径部署，dist 需放在同名子目录下）
  base: process.env.VITE_BASE || '/pv-climate-simulation-/',
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  server: {
    port: 3010,
    strictPort: true, // 端口被占用时直接报错，避免漂移到其他端口
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  },
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: undefined
      }
    }
  }
})
