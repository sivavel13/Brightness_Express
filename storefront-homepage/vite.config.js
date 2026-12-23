import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { viteSingleFile } from 'vite-plugin-singlefile'
import { theme } from './src/config/theme.js'

// Lets CSS write @media (--tablet) with the widths taken from theme.js.
const { tablet, desktop } = theme.breakpoints
const queries = { '(--mobile)': `(max-width: ${tablet - 0.02}px)`, '(--tablet)': `(min-width: ${tablet}px)`, '(--desktop)': `(min-width: ${desktop}px)` }
const breakpoints = { postcssPlugin: 'theme-breakpoints', AtRule: { media: (r) => { if (queries[r.params]) r.params = queries[r.params] } } }

const proxy = {
  '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true },
  '/static': { target: 'http://127.0.0.1:8000', changeOrigin: true },
}

export default defineConfig(({ mode }) => ({
  plugins: [react(), mode === 'preview' && viteSingleFile()],
  css: { postcss: { plugins: [breakpoints] } },
  server: { proxy },
  preview: { proxy },
  build: { outDir: mode === 'preview' ? 'dist-preview' : 'dist' },
}))
