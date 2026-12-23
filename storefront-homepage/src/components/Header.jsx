import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { Search, User, Heart, ShoppingCart, Menu, Home, LayoutGrid, X } from 'lucide-react'
import logoImg from '../assets/Brightness_Express_Logo.png'
import { site } from '../config/site'
import { useStore } from '../state/store'
import { Dialog, IconButton } from './ui'

export function AnnouncementBar() {
  const [i, setI] = useState(0)
  const [hidden, setHidden] = useState(false)
  const [paused, setPaused] = useState(false)
  useEffect(() => {
    if (paused || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const t = setInterval(() => setI((n) => (n + 1) % site.announcements.length), 5000)
    return () => clearInterval(t)
  }, [paused])
  if (hidden) return null
  return (
    <aside className="announce" aria-label="Announcements" onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)}>
      <p>{site.announcements[i]}</p>
      <IconButton label="Dismiss announcement" onClick={() => setHidden(true)}><X size={16} /></IconButton>
    </aside>
  )
}

export const Logo = () => (
  <Link to="/" className="logo">
    <img src={logoImg} alt="" className="logo__img" width="44" height="44" />
    <span>{site.name}</span>
  </Link>
)

export function SearchForm({ initial = '', onDone }) {
  const [q, setQ] = useState(initial)
  const navigate = useNavigate()
  const submit = (e) => {
    e.preventDefault()
    if (!q.trim()) return
    navigate(`/search?q=${encodeURIComponent(q.trim())}`)
    onDone?.()
  }
  return (
    <form role="search" className="inline-form" onSubmit={submit}>
      <input type="search" aria-label="Search products" placeholder="Search products" value={q} onChange={(e) => setQ(e.target.value)} autoFocus={!!onDone} />
      <button className="btn btn--primary">Search</button>
    </form>
  )
}

export function Header() {
  const { count, wishlist, setCartOpen } = useStore()
  const [menu, setMenu] = useState(false)
  const [searching, setSearching] = useState(false)
  const navigate = useNavigate()
  const { pathname } = useLocation()
  useEffect(() => { setMenu(false); setSearching(false) }, [pathname])
  const links = site.nav.map((l) => <NavLink key={l.to} to={l.to} end={l.to === '/'}>{l.label}</NavLink>)
  return (
    <header className="header">
      <div className="container header__row">
        <IconButton className="header__burger" label="Open menu" aria-expanded={menu} onClick={() => setMenu(true)}><Menu /></IconButton>
        <Logo />
        <nav className="header__nav" aria-label="Main">{links}</nav>
        <div className="header__icons">
          <IconButton label="Search" aria-expanded={searching} onClick={() => setSearching(!searching)}><Search /></IconButton>
          <IconButton className="hide-mobile" label="Account" onClick={() => navigate('/account')}><User /></IconButton>
          <IconButton className="hide-mobile" label="Wishlist" badge={wishlist.length} onClick={() => navigate('/wishlist')}><Heart /></IconButton>
          <IconButton className="hide-mobile" label="Cart" badge={count} onClick={() => setCartOpen(true)}><ShoppingCart /></IconButton>
        </div>
      </div>
      {searching && <div className="container header__search"><SearchForm onDone={() => setSearching(false)} /></div>}
      <Dialog open={menu} onClose={() => setMenu(false)} title="Menu" variant="left">
        <nav className="menu-links" aria-label="Mobile" onClick={(e) => e.target.closest('a') && setMenu(false)}>
          {links}
          <NavLink to="/account">Account</NavLink>
          <NavLink to="/wishlist">Wishlist</NavLink>
        </nav>
      </Dialog>
    </header>
  )
}

export function BottomNav() {
  const { count, setCartOpen } = useStore()
  const items = [['/', 'Home', Home], ['/categories', 'Categories', LayoutGrid], ['/wishlist', 'Wishlist', Heart], ['/account', 'Account', User]]
  return (
    <nav className="bottom-nav" aria-label="Quick">
      {items.map(([to, label, Icon]) => <NavLink key={to} to={to} end={to === '/'}><Icon size={20} aria-hidden="true" />{label}</NavLink>)}
      <button type="button" onClick={() => setCartOpen(true)}>
        <ShoppingCart size={20} aria-hidden="true" />Cart{count > 0 && <span className="count">{count}</span>}
      </button>
    </nav>
  )
}
