// Pure business rules, no UI.
import { site } from '../config/site'

export const money = (n) => new Intl.NumberFormat(site.currency.locale, { style: 'currency', currency: site.currency.code, maximumFractionDigits: 0 }).format(n)
export const discount = (p) => p.originalPrice > p.price ? Math.round((1 - p.price / p.originalPrice) * 100) : 0
export const onOffer = (p) => p.offerActive && discount(p) > 0
export const search = (products, categories, q) => {
  const words = q.toLowerCase().trim().split(/\s+/).filter(Boolean)
  if (!words.length) return []
  return products.filter((p) => {
    const hay = `${p.productCode ?? ''} ${p.name} ${p.brand ?? ''} ${p.categoryPath ?? ''} ${p.description ?? ''} ${p.keywords ?? ''} ${categories.find((c) => c.id === p.categoryId)?.name ?? ''}`.toLowerCase()
    return words.every((w) => hay.includes(w))
  })
}
export const setQty = (cart, id, qty) => {
  const next = { ...cart }
  if (qty <= 0) delete next[id]
  else next[id] = Math.min(qty, 99)
  return next
}
export const isEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)
