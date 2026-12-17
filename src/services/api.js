// The only file that knows where data comes from. Replace bodies with fetch() calls.
import { categories, products, slides } from '../data/mock'

const wait = (data, ms = 350) => new Promise((r) => setTimeout(() => r(data), ms))
const cache = new Map()
const once = (key, load) => {
  if (!cache.has(key)) cache.set(key, load().catch((e) => { cache.delete(key); throw e }))
  return cache.get(key)
}

export const api = {
  getSlides: () => once('slides', () => wait(slides)),
  getCategories: () => once('categories', () => wait(categories)),
  getProducts: () => once('products', () => wait(products)),
  // Demo only: nothing is stored or sent. POST to your newsletter endpoint here.
  subscribe: async (email) => {
    await wait(null, 700)
    if (email.endsWith('@fail.test')) throw new Error('We could not subscribe you. Please try again.')
  },
}
