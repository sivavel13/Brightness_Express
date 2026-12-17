import { createContext, useContext, useEffect, useRef, useState } from 'react'
import { setQty } from '../services/catalog'

const Ctx = createContext(null)
export const useStore = () => useContext(Ctx)

function usePersisted(key, initial) {
  const [value, set] = useState(() => {
    try { return JSON.parse(localStorage.getItem(key)) ?? initial } catch { return initial }
  })
  useEffect(() => { try { localStorage.setItem(key, JSON.stringify(value)) } catch { /* storage blocked */ } }, [key, value])
  return [value, set]
}

export function StoreProvider({ children }) {
  const [cart, setCart] = usePersisted('cart', {})
  const [wishlist, setWishlist] = usePersisted('wishlist', [])
  const [user, setUser] = usePersisted('demoUser', null) // demo only: replace with real auth
  const [cartOpen, setCartOpen] = useState(false)
  const [loginOpen, setLoginOpen] = useState(false)
  const [toast, setToast] = useState(null)
  const pending = useRef(null)
  const timer = useRef()

  const notify = (message) => {
    clearTimeout(timer.current)
    setToast(message)
    timer.current = setTimeout(() => setToast(null), 3000)
  }
  const add = (p) => {
    setCart((c) => setQty(c, p.id, (c[p.id] || 0) + 1))
    setCartOpen(true)
  }
  const update = (id, qty) => setCart((c) => setQty(c, id, qty))
  const toggleWish = (id) => {
    if (!user) { pending.current = id; setLoginOpen(true); return }
    const has = wishlist.includes(id)
    setWishlist(has ? wishlist.filter((x) => x !== id) : [...wishlist, id])
    notify(has ? 'Removed from wishlist' : 'Saved to wishlist')
  }
  const login = (email) => {
    setUser({ email })
    setLoginOpen(false)
    const id = pending.current
    pending.current = null
    if (id) setWishlist((w) => w.includes(id) ? w : [...w, id])
    notify(id ? 'Signed in and saved to wishlist' : 'Signed in')
  }
  const logout = () => { setUser(null); notify('Signed out') }
  const closeLogin = () => { pending.current = null; setLoginOpen(false) }

  const value = {
    cart, add, update, count: Object.values(cart).reduce((a, b) => a + b, 0),
    wishlist: user ? wishlist : [], toggleWish,
    user, login, logout, loginOpen, openLogin: () => setLoginOpen(true), closeLogin,
    cartOpen, setCartOpen, toast,
  }
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}
