// Placeholder artwork, tinted from the theme. Delete once real photos are wired in.
import { theme } from '../config/theme'
const { primary: P, secondary: S, accent: A, background: B, text: T, surface: W } = theme.colors

const shapes = {
  pot: `<rect x="120" y="190" width="160" height="110" rx="24" fill="${P}"/><rect x="105" y="172" width="190" height="24" rx="12" fill="${T}"/><circle cx="200" cy="160" r="14" fill="${A}"/>`,
  bottle: `<rect x="155" y="130" width="90" height="180" rx="28" fill="${P}"/><rect x="177" y="90" width="46" height="46" rx="8" fill="${T}"/><rect x="155" y="195" width="90" height="62" fill="${W}"/><circle cx="200" cy="226" r="18" fill="${A}"/>`,
  jar: `<rect x="130" y="155" width="140" height="150" rx="34" fill="${A}"/><rect x="142" y="120" width="116" height="42" rx="10" fill="${P}"/><rect x="155" y="200" width="90" height="56" rx="10" fill="${W}"/>`,
  toy: `<circle cx="152" cy="145" r="34" fill="${A}"/><circle cx="248" cy="145" r="34" fill="${A}"/><circle cx="200" cy="215" r="90" fill="${A}"/><circle cx="172" cy="200" r="9" fill="${T}"/><circle cx="228" cy="200" r="9" fill="${T}"/><ellipse cx="200" cy="245" rx="34" ry="24" fill="${W}"/><circle cx="200" cy="236" r="10" fill="${T}"/>`,
  tube: `<path d="M150 100h100l-18 190h-64z" fill="${P}"/><rect x="164" y="288" width="72" height="30" rx="6" fill="${T}"/><circle cx="200" cy="175" r="26" fill="${W}"/>`,
}

const uri = (svg) => `data:image/svg+xml,${encodeURIComponent(svg)}`
const svg = (w, h, inner) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" preserveAspectRatio="xMidYMid slice">${inner}</svg>`

export const art = (shape, tint = S) => uri(svg(400, 400,
  `<rect width="400" height="400" fill="${B}"/><rect width="400" height="400" fill="${tint}" opacity=".32"/><ellipse cx="200" cy="318" rx="120" ry="16" fill="${T}" opacity=".12"/>${shapes[shape]}`))

export const banner = (a, b, c) => uri(svg(1600, 640,
  `<rect width="1600" height="640" fill="${S}"/><circle cx="1220" cy="260" r="360" fill="${B}" opacity=".7"/><rect y="520" width="1600" height="120" fill="${P}" opacity=".35"/>` +
  [[a, 670, 230, .8], [b, 810, 150, 1], [c, 1020, 230, .8]].map(([s, x, y, k]) => `<g transform="translate(${x} ${y}) scale(${k})">${shapes[s]}</g>`).join('')))
export const tints = { green: S, amber: A, primary: P }
