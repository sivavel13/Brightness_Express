import { useState } from 'react'
import { Link } from 'react-router-dom'
import { BadgeCheck, ShieldCheck, Truck, Headphones, ChevronLeft, ChevronRight } from 'lucide-react'
import { api } from '../services/api'
import { isEmail, onOffer } from '../services/catalog'
import { useData } from '../state/useData'
import { Button, ErrorState, IconButton, Section, Skeletons, Empty } from '../components/ui'
import { CategoryCard, ProductGrid } from '../components/cards'

// Slides change only when the customer asks: no auto-rotation.
export function Hero() {
  const { data, loading, error, retry } = useData(api.getSlides)
  const [i, setI] = useState(0)
  if (loading) return <div className="hero skeleton" role="status" aria-label="Loading banner" />
  if (error) return <ErrorState retry={retry} />
  if (!data.length) return null
  const s = data[i]
  const go = (d) => setI((i + d + data.length) % data.length)
  return (
    <section className={s.fullBanner ? 'hero hero--banner' : 'hero'} aria-roledescription="carousel" aria-label="Promotions">
      {s.fullBanner ? (
        <Link to={s.to} className="hero__link">
          <img key={s.id} src={s.image} alt={s.alt || s.title} fetchPriority="high" />
        </Link>
      ) : (
        <>
          <img key={s.id} src={s.image} alt="" fetchPriority="high" />
          <div className="container hero__content" aria-live="polite">
            <h1>{s.title}</h1><p>{s.text}</p>
            <Button to={s.to} variant="accent">{s.cta}</Button>
          </div>
        </>
      )}
      {data.length > 1 && (
        <div className="hero__controls">
          <IconButton label="Previous slide" onClick={() => go(-1)}><ChevronLeft /></IconButton>
          <span>{i + 1} / {data.length}</span>
          <IconButton label="Next slide" onClick={() => go(1)}><ChevronRight /></IconButton>
        </div>
      )}
    </section>
  )
}

export function Categories({ title = 'Shop by category' }) {
  const { data, loading, error, retry } = useData(api.getCategories)
  return (
    <Section id="categories" title={title}>
      {loading ? <Skeletons count={5} className="grid-categories" />
        : error ? <ErrorState retry={retry} />
        : !data.length ? <Empty title="No categories yet" text="Please check back soon." />
        : <div className="grid-categories">{data.map((c) => <CategoryCard key={c.id} category={c} />)}</div>}
    </Section>
  )
}

export function Featured() {
  const { data, loading, error, retry } = useData(api.getProducts)
  const list = data?.filter((p) => p.featured)
  return (
    <Section id="featured" title="Featured products" action={<Button to="/shop" variant="ghost">View all</Button>}>
      {loading ? <Skeletons count={6} className="grid-products" />
        : error ? <ErrorState retry={retry} />
        : list.length ? <ProductGrid products={list} />
        : <Empty title="No featured products yet" text="Please check back soon." />}
    </Section>
  )
}

export function Offers() {
  const { data } = useData(api.getProducts)
  const list = data?.filter(onOffer)
  if (!list?.length) return null // no active offers: no section
  return (
    <div className="band">
      <Section id="offers" title="Offers right now" action={<Button to="/offers" variant="ghost">All offers</Button>}>
        <ProductGrid products={list.slice(0, 3)} cta="View offer" />
      </Section>
    </div>
  )
}

const reasons = [
  [BadgeCheck, 'Quality products', 'Carefully selected items for everyday use.'],
  [ShieldCheck, 'Secure payments', 'Checkout designed to keep your details safe.'],
  [Truck, 'Reliable delivery', 'Clear updates from dispatch to your door.'],
  [Headphones, 'Customer support', 'Friendly help when you need it.'],
]
export const WhyUs = () => (
  <Section id="why" title="Why shop with us?">
    <ul className="grid-why">
      {reasons.map(([Icon, title, text]) => (
        <li key={title} className="card why"><Icon aria-hidden="true" size={28} /><h3>{title}</h3><p>{text}</p></li>
      ))}
    </ul>
  </Section>
)

export function Newsletter() {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState({ type: 'idle', message: '' })
  const submit = async (e) => {
    e.preventDefault()
    if (!isEmail(email)) return setStatus({ type: 'error', message: 'Enter a valid email address, like name@example.com.' })
    setStatus({ type: 'loading', message: '' })
    try {
      await api.subscribe(email)
      setEmail('')
      setStatus({ type: 'success', message: 'Thank you for subscribing.' })
    } catch (err) {
      setStatus({ type: 'error', message: err.message })
    }
  }
  return (
    <section className="container section">
      <div className="newsletter">
        <h2>Get offers in your inbox</h2>
        <p>New arrivals and deals. Unsubscribe any time.</p>
        <form onSubmit={submit} noValidate className="inline-form">
          <input type="email" aria-label="Email address" placeholder="Your email" autoComplete="email" value={email}
            aria-invalid={status.type === 'error'} aria-describedby="news-msg"
            onChange={(e) => { setEmail(e.target.value); setStatus({ type: 'idle', message: '' }) }} />
          <button className="btn btn--primary" disabled={status.type === 'loading'}>{status.type === 'loading' ? 'Subscribing…' : 'Subscribe'}</button>
        </form>
        <p id="news-msg" role="status" className={`msg msg--${status.type}`}>{status.message}</p>
      </div>
    </section>
  )
}
