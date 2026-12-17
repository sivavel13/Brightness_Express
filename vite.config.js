import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { viteSingleFile } from 'vite-plugin-singlefile'
import { theme } from './src/config/theme.js'

// Lets CSS write @media (--tablet) with the widths taken from theme.js.
const { tablet, desktop } = theme.breakpoints
const queries = { '(--mobile)': `(max-width: ${tablet - 0.02}px)`, '(--tablet)': `(min-width: ${tablet}px)`, '(--desktop)': `(min-width: ${desktop}px)` }
const breakpoints = { postcssPlugin: 'theme-breakpoints', AtRule: { media: (r) => { if (queries[r.params]) r.params = queries[r.params] } } }

export default defineConfig(({ mode }) => ({
  plugins: [react(), mode === 'preview' && viteSingleFile()],
  css: { postcss: { plugins: [breakpoints] } },
  build: { outDir: mode === 'preview' ? 'dist-preview' : 'dist' },
}))
