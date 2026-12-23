import { theme } from './theme'

const kebab = (s) => s.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase())

/** Turns theme.js into CSS variables (--color-primary, --space-4 …) and loads the fonts. */
export function applyTheme(t = theme) {
  const root = document.documentElement.style
  const set = (prefix, group) =>
    Object.entries(group).forEach(([k, v]) => root.setProperty(`--${prefix}-${kebab(k)}`, v))
  set('color', t.colors)
  set('text', t.text)
  set('space', t.space)
  set('radius', t.radius)
  set('shadow', t.shadows)
  set('button', t.button)
  set('card', t.card)
  set('layout', t.layout)
  set('motion', t.motion)
  set('weight', t.fonts.weights)
  root.setProperty('--font-heading', `'${t.fonts.heading}', system-ui, sans-serif`)
  root.setProperty('--font-body', `'${t.fonts.body}', system-ui, sans-serif`)

  const weights = [400, ...Object.values(t.fonts.weights)].join(';')
  const families = [...new Set([t.fonts.heading, t.fonts.body])]
    .map((f) => `family=${f.replace(/ /g, '+')}:wght@${weights}`).join('&')
  const link = document.createElement('link')
  link.rel = 'stylesheet'
  link.href = `https://fonts.googleapis.com/css2?${families}&display=swap`
  document.head.appendChild(link)
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', t.colors.primary)
}
