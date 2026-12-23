import { useState } from 'react'
import { Minus, Plus, Trash2 } from 'lucide-react'
import { useStore } from '../state/store'
import { useData } from '../state/useData'
import { api } from '../services/api'
import { isEmail, money } from '../services/catalog'
import { Button, Dialog, Empty, ErrorState, IconButton, Skeletons } from './ui'

export function CartLines() {
  const { cart, update } = useStore()
  const { data, loading, error, retry } = useData(api.getProducts)
  if (loading) return <Skeletons count={2} className="stack" />
  if (error) return <ErrorState retry={retry} />
  const lines = data.filter((p) => cart[p.id])
  if (!lines.length) return <Empty title="Your cart is empty" text="Add a product and it will show up here." />
  return (
    <>
      <ul className="lines">
        {lines.map((p) => (
          <li key={p.id}>
            <img src={p.image} alt="" width="72" height="72" />
            <div>
              <p>{p.name}</p><strong>{money(p.price * cart[p.id])}</strong>
              <div className="qty">
                <IconButton label={`Decrease quantity of ${p.name}`} onClick={() => update(p.id, cart[p.id] - 1)}><Minus size={16} /></IconButton>
                <output aria-live="polite">{cart[p.id]}</output>
                <IconButton label={`Increase quantity of ${p.name}`} onClick={() => update(p.id, cart[p.id] + 1)}><Plus size={16} /></IconButton>
                <IconButton label={`Remove ${p.name}`} onClick={() => update(p.id, 0)}><Trash2 size={16} /></IconButton>
              </div>
            </div>
          </li>
        ))}
      </ul>
      <p className="total"><span>Subtotal</span><strong>{money(lines.reduce((s, p) => s + p.price * cart[p.id], 0))}</strong></p>
    </>
  )
}

export function LoginForm() {
  const { login } = useStore()
  const [email, setEmail] = useState('')
  const [error, setError] = useState('')
  const submit = (e) => {
    e.preventDefault()
    if (isEmail(email)) login(email)
    else setError('Enter a valid email address.')
  }
  return (
    <form onSubmit={submit} noValidate className="stack">
      <p>Sign in to use your wishlist. This is a demo sign-in: no password, nothing is sent.</p>
      <label htmlFor="login-email">Email</label>
      <input id="login-email" type="email" autoComplete="email" value={email} aria-invalid={!!error} onChange={(e) => { setEmail(e.target.value); setError('') }} />
      {error && <p className="msg msg--error" role="alert">{error}</p>}
      <button className="btn btn--primary">Sign in</button>
    </form>
  )
}

export function Overlays() {
  const { cartOpen, setCartOpen, loginOpen, closeLogin, toast, count } = useStore()
  return (
    <>
      <Dialog open={cartOpen} onClose={() => setCartOpen(false)} title={`Your cart (${count})`} variant="right">
        <CartLines />
        <div className="stack">
          {count > 0 && <Button variant="accent" to="/checkout" onClick={() => setCartOpen(false)}>Order now</Button>}
          {count > 0 && <Button to="/cart" onClick={() => setCartOpen(false)}>View cart</Button>}
          <Button variant="ghost" onClick={() => setCartOpen(false)}>Continue shopping</Button>
        </div>
      </Dialog>
      <Dialog open={loginOpen} onClose={closeLogin} title="Sign in" variant="center"><LoginForm /></Dialog>
      <div className="toast-region" role="status">{toast && <div className="toast">{toast}</div>}</div>
    </>
  )
}
