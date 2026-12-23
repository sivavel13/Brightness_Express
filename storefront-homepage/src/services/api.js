// Connects the storefront UI to the FastAPI backend.
const BASE = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')

const cache = new Map()
const once = (key, load) => {
  if (!cache.has(key)) cache.set(key, load().catch((e) => { cache.delete(key); throw e }))
  return cache.get(key)
}

const resolveMedia = (item) =>
  BASE && typeof item?.image === 'string' && item.image.startsWith('/')
    ? { ...item, image: `${BASE}${item.image}` }
    : item

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options)
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = data?.detail
    const message = Array.isArray(detail)
      ? detail.map((d) => d.msg).filter(Boolean).join(' ')
      : detail || data?.message || `Request failed (${res.status})`
    throw new Error(message)
  }
  return data
}

export const api = {
  getSlides: () => once('slides', () => request('/api/slides').then((list) => list.map(resolveMedia))),
  getCategories: () => once('categories', () => request('/api/categories').then((list) => list.map(resolveMedia))),
  getProducts: () => once('products', () => request('/api/products').then((list) => list.map(resolveMedia))),
  subscribe: (email) =>
    request('/api/newsletter/subscribe', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email }),
    }),
  createCustomer: (payload) =>
    request('/api/customers', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  createOrder: (payload) =>
    request('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getOrders: (customerId) =>
    request(customerId ? `/api/orders?customer_id=${encodeURIComponent(customerId)}` : '/api/orders'),
  getOrder: (orderRef) => request(`/api/orders/${encodeURIComponent(orderRef)}`),
}
