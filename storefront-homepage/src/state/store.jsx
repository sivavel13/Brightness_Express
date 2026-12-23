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
  const [lastCustomer, setLastCustomer] = usePersisted('lastCustomer', null)
  const [recentOrders, setRecentOrders] = usePersisted('recentOrders', [])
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
  const add = (p, quantity = 1) => {
    setCart((c) => setQty(c, p.id, (c[p.id] || 0) + quantity))
    setCartOpen(true)
  }
  const update = (id, qty) => setCart((c) => setQty(c, id, qty))
  const clearCart = () => setCart({})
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
  const saveOrderRecord = (order) => {
    if (order?.customer) {
      setLastCustomer({
        full_name: order.customer.full_name,
        mobile: order.customer.mobile,
        email: order.customer.email,
        address: order.customer.address,
        pincode: order.customer.pincode,
      })
    }
    if (order?.order_number) {
      setRecentOrders((prev) => [order.order_number, ...prev.filter((n) => n !== order.order_number)].slice(0, 20))
    }
    notify(`Order ${order?.order_number ?? ''} placed`)
  }

  const value = {
    cart, add, update, clearCart, count: Object.values(cart).reduce((a, b) => a + b, 0),
    wishlist: user ? wishlist : [], toggleWish,
    user, login, logout, loginOpen, openLogin: () => setLoginOpen(true), closeLogin,
    cartOpen, setCartOpen, toast, notify,
    lastCustomer, recentOrders, saveOrderRecord,
  }
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}
