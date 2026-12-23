import { useEffect, useState } from 'react'
import { CheckCircle2, Minus, Package, Plus, ShoppingBag, ShoppingCart, Star } from 'lucide-react'
import { Link, useLocation, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { api } from '../services/api'
import { isEmail, money, onOffer, search } from '../services/catalog'
import { site } from '../config/site'
import { useData } from '../state/useData'
import { useStore } from '../state/store'
import { Button, Empty, ErrorState, IconButton, Skeletons } from '../components/ui'
import { Price, ProductGrid } from '../components/cards'
import { CartLines, LoginForm } from '../components/overlays'
import { SearchForm } from '../components/Header'
import { Categories, Featured, Hero, Newsletter, Offers, WhyUs } from '../sections/Home'

const FREE_DELIVERY_THRESHOLD = 999
const STANDARD_DELIVERY_CHARGE = 49

export const HomePage = () => <><Hero /><Categories /><Featured /><Offers /><WhyUs /><Newsletter /></>

const Page = ({ title, children }) => <div className="container section page"><h1>{title}</h1>{children}</div>
const browse = <Button to="/shop">Browse products</Button>

/** Loads the catalogue and renders one filtered view of it. */
function Listing({ title, filter, empty, header }) {
  const products = useData(api.getProducts)
  const categories = useData(api.getCategories)
  const failed = products.error || categories.error
  const ready = products.data && categories.data
  const list = ready ? filter(products.data, categories.data) : []
  return (
    <Page title={typeof title === 'function' ? title(categories.data) : title}>
      {header}
      {failed ? <ErrorState retry={() => { products.retry(); categories.retry() }} />
        : !ready ? <Skeletons count={6} className="grid-products" />
        : list.length ? <ProductGrid products={list} />
        : <Empty title="Nothing here yet" text={empty} action={browse} />}
    </Page>
  )
}

export const ShopPage = () => <Listing title="All products" filter={(p) => p} empty="No products yet." />
export const OffersPage = () => <Listing title="Offers" filter={(p) => p.filter(onOffer)} empty="There are no active offers right now." />
export function CategoryPage() {
  const { id } = useParams()
  return <Listing title={(c) => c?.find((x) => x.id === id)?.name ?? 'Category'} filter={(p) => p.filter((x) => x.categoryId === id)} empty="No products in this category yet." />
}
export function SearchPage() {
  const q = useSearchParams()[0].get('q') ?? ''
  return <Listing title={q ? `Results for “${q}”` : 'Search'} header={<SearchForm key={q} initial={q} />} filter={(p, c) => search(p, c, q)} empty={q ? 'No matches. Try a shorter or different word.' : 'Type a product or category name.'} />
}
export function WishlistPage() {
  const { user, wishlist } = useStore()
  if (!user) return <Page title="Wishlist"><div className="narrow"><LoginForm /></div></Page>
  return <Listing title="Wishlist" filter={(p) => p.filter((x) => wishlist.includes(x.id))} empty="Tap the heart on a product to save it." />
}
export function ProductPage() {
  const { id } = useParams()
  const { data, loading, error, retry } = useData(api.getProducts)
  const { add, toggleWish, wishlist } = useStore()
  const [qty, setQty] = useState(1)
  useEffect(() => { setQty(1) }, [id])
  if (loading) return <Page title="Loading…"><Skeletons count={1} className="narrow" /></Page>
  if (error) return <ErrorState retry={retry} />
  const p = data.find((x) => x.id === id || x.productCode?.toUpperCase() === id?.toUpperCase())
  if (!p) return <NotFound />
  return (
    <div className="container section detail">
      <img src={p.image} alt={p.name} />
      <div className="stack">
        {p.categoryPath && (
          <p className="detail__meta">
            <Link to={`/category/${p.categoryId}`}>{p.categoryPath}</Link>
          </p>
        )}
        <h1>{p.name}</h1>
        {p.brand && <p className="detail__brand">Brand: <strong>{p.brand}</strong></p>}
        {p.rating != null && <p className="rating"><Star size={14} fill="currentColor" aria-hidden="true" /> {p.rating}<span className="sr-only"> out of 5</span></p>}
        <Price product={p} />
        <p>{p.description}</p>
        <div className="detail__qty">
          <span>Quantity</span>
          <div className="qty">
            <IconButton label="Decrease quantity" onClick={() => setQty((n) => Math.max(1, n - 1))}><Minus size={16} /></IconButton>
            <output aria-live="polite">{qty}</output>
            <IconButton label="Increase quantity" onClick={() => setQty((n) => Math.min(99, n + 1))}><Plus size={16} /></IconButton>
          </div>
        </div>
        <div className="detail__actions">
          <Button variant="accent" to={`/checkout?product=${encodeURIComponent(p.id)}&qty=${qty}`}><ShoppingBag size={18} aria-hidden="true" /> Order now</Button>
          <Button onClick={() => add(p, qty)}><ShoppingCart size={18} aria-hidden="true" /> Add to cart</Button>
          <Button variant="ghost" aria-pressed={wishlist.includes(p.id)} onClick={() => toggleWish(p.id)}>{wishlist.includes(p.id) ? 'Remove from wishlist' : 'Add to wishlist'}</Button>
        </div>
        {p.features?.length > 0 && (
          <section className="detail__section">
            <h2>Key Features</h2>
            <ul className="features">
              {p.features.map((item) => <li key={item}>{item}</li>)}
            </ul>
          </section>
        )}
        {p.fullDescription?.length > 0 && (
          <section className="detail__section">
            <h2>Product Description</h2>
            {p.fullDescription.map((para) => <p key={para}>{para}</p>)}
          </section>
        )}
        {p.specifications?.length > 0 && (
          <section className="detail__section">
            <h2>Product Specifications</h2>
            <dl className="specs">
              {p.specifications.map((spec) => (
                <div key={spec.label} className="specs__row">
                  <dt>{spec.label}</dt>
                  <dd>{spec.value}</dd>
                </div>
              ))}
            </dl>
          </section>
        )}
      </div>
    </div>
  )
}
export const CategoriesPage = () => <Categories title="All categories" />
export function CartPage() {
  const { count } = useStore()
  return (
    <Page title="Cart">
      <div className="narrow stack">
        <CartLines />
        {count > 0 && (
          <>
            <p className="detail__meta">Free delivery on orders of {money(FREE_DELIVERY_THRESHOLD)} or more; {money(STANDARD_DELIVERY_CHARGE)} delivery charge below that.</p>
            <Button variant="accent" to="/checkout"><ShoppingBag size={18} aria-hidden="true" /> Order now</Button>
          </>
        )}
        <Button to="/shop" variant="ghost">Continue shopping</Button>
      </div>
    </Page>
  )
}

export function CheckoutPage() {
  const [params] = useSearchParams()
  const directProductId = params.get('product')
  const initialDirectQty = Math.min(99, Math.max(1, Number.parseInt(params.get('qty') || '1', 10) || 1))
  const [directQty, setDirectQty] = useState(initialDirectQty)
  useEffect(() => { setDirectQty(initialDirectQty) }, [directProductId, initialDirectQty])

  const { data: products, loading, error, retry } = useData(api.getProducts)
  const { cart, update, clearCart, user, lastCustomer, saveOrderRecord } = useStore()
  const navigate = useNavigate()

  const [form, setForm] = useState(() => ({
    full_name: lastCustomer?.full_name ?? '',
    mobile: lastCustomer?.mobile ?? '',
    email: lastCustomer?.email ?? user?.email ?? '',
    address: lastCustomer?.address ?? '',
    pincode: lastCustomer?.pincode ?? '',
  }))
  const [paymentMethod, setPaymentMethod] = useState('cash_on_delivery')
  const [submitting, setSubmitting] = useState(false)
  const [formError, setFormError] = useState('')

  if (loading) return <Page title="Order details"><Skeletons count={2} className="stack" /></Page>
  if (error) return <ErrorState retry={retry} />

  const orderLines = directProductId
    ? (() => {
        const match = products.find((x) => x.id === directProductId || x.productCode?.toUpperCase() === directProductId.toUpperCase())
        return match ? [{ product: match, quantity: directQty }] : []
      })()
    : products.filter((p) => cart[p.id]).map((p) => ({ product: p, quantity: cart[p.id] }))

  if (!orderLines.length) {
    return (
      <Page title="Order details">
        <Empty
          title={directProductId ? 'Product not found' : 'Your cart is empty'}
          text={directProductId ? 'That product could not be found in the catalogue.' : 'Add a product to place an order.'}
          action={browse}
        />
      </Page>
    )
  }

  const subtotal = orderLines.reduce((sum, line) => sum + line.product.price * line.quantity, 0)
  const deliveryCharge = subtotal >= FREE_DELIVERY_THRESHOLD ? 0 : STANDARD_DELIVERY_CHARGE
  const totalAmount = subtotal + deliveryCharge

  const setField = (key) => (e) => {
    setForm((prev) => ({ ...prev, [key]: e.target.value }))
    setFormError('')
  }

  const submit = async (e) => {
    e.preventDefault()
    const fullName = form.full_name.trim()
    const mobile = form.mobile.trim()
    const mobileDigits = mobile.replace(/\D/g, '')
    const email = form.email.trim()
    const address = form.address.trim()
    const pincode = form.pincode.trim()

    if (fullName.length < 2) return setFormError('Enter your full name (at least 2 characters).')
    if (mobileDigits.length < 7 || mobileDigits.length > 15) return setFormError('Enter a valid mobile number (7 to 15 digits).')
    if (!isEmail(email)) return setFormError('Enter a valid email address, like name@example.com.')
    if (address.length < 5) return setFormError('Enter your full delivery address.')
    if (!/^[A-Za-z0-9][A-Za-z0-9\s-]{2,10}[A-Za-z0-9]$/.test(pincode)) return setFormError('Enter a valid postal/pincode.')

    setSubmitting(true)
    setFormError('')
    try {
      const order = await api.createOrder({
        customer: { full_name: fullName, mobile, email, address, pincode },
        items: orderLines.map((line) => ({ product_id: line.product.id, quantity: line.quantity })),
        payment_method: paymentMethod,
      })
      saveOrderRecord(order)
      if (!directProductId) clearCart()
      navigate(`/order/${encodeURIComponent(order.order_number)}`, { state: { order } })
    } catch (err) {
      setFormError(err.message || 'Could not place order. Please check your details and try again.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Page title="Order details">
      <div className="checkout">
        <form className="card checkout__form stack" onSubmit={submit} noValidate>
          <h2>Customer & delivery details</h2>
          <div className="field">
            <label htmlFor="cust-name">Full name</label>
            <input id="cust-name" type="text" autoComplete="name" value={form.full_name} onChange={setField('full_name')} placeholder="Enter your full name" required />
          </div>
          <div className="form-grid">
            <div className="field">
              <label htmlFor="cust-mobile">Mobile number</label>
              <input id="cust-mobile" type="tel" autoComplete="tel" value={form.mobile} onChange={setField('mobile')} placeholder="e.g. 9876543210" required />
            </div>
            <div className="field">
              <label htmlFor="cust-email">Email</label>
              <input id="cust-email" type="email" autoComplete="email" value={form.email} onChange={setField('email')} placeholder="name@example.com" required />
            </div>
          </div>
          <div className="field">
            <label htmlFor="cust-address">Delivery address</label>
            <textarea id="cust-address" rows="3" autoComplete="street-address" value={form.address} onChange={setField('address')} placeholder="House/flat no, street, area, city" required />
          </div>
          <div className="field narrow-field">
            <label htmlFor="cust-pincode">Pincode / Postal code</label>
            <input id="cust-pincode" type="text" autoComplete="postal-code" value={form.pincode} onChange={setField('pincode')} placeholder="e.g. 600001" required />
          </div>

          <fieldset className="payment-box">
            <legend>Payment method</legend>
            <label className="radio-option">
              <input type="radio" name="payment_method" value="cash_on_delivery" checked={paymentMethod === 'cash_on_delivery'} onChange={(e) => setPaymentMethod(e.target.value)} />
              <span><strong>Cash on Delivery</strong> — Pay when your order arrives (no online payment).</span>
            </label>
            <label className="radio-option">
              <input type="radio" name="payment_method" value="pay_on_delivery" checked={paymentMethod === 'pay_on_delivery'} onChange={(e) => setPaymentMethod(e.target.value)} />
              <span><strong>Pay on Delivery</strong> — Pay at doorstep on delivery.</span>
            </label>
          </fieldset>

          {formError && <p className="msg msg--error" role="alert">{formError}</p>}
          <button className="btn btn--accent" disabled={submitting}>
            <ShoppingBag size={18} aria-hidden="true" />
            {submitting ? 'Placing order…' : `Place order (${money(totalAmount)})`}
          </button>
        </form>

        <aside className="card checkout__summary stack" aria-label="Order summary">
          <h2>Order summary</h2>
          <ul className="lines">
            {orderLines.map(({ product, quantity }) => (
              <li key={product.id}>
                <img src={product.image} alt="" width="72" height="72" />
                <div className="stack-xs">
                  <p>{product.name}</p>
                  <p className="detail__meta">{money(product.price)} each</p>
                  <div className="qty">
                    <IconButton
                      label={`Decrease quantity of ${product.name}`}
                      onClick={() => directProductId ? setDirectQty((q) => Math.max(1, q - 1)) : update(product.id, quantity - 1)}
                    >
                      <Minus size={16} />
                    </IconButton>
                    <output aria-live="polite">{quantity}</output>
                    <IconButton
                      label={`Increase quantity of ${product.name}`}
                      onClick={() => directProductId ? setDirectQty((q) => Math.min(99, q + 1)) : update(product.id, quantity + 1)}
                    >
                      <Plus size={16} />
                    </IconButton>
                  </div>
                </div>
                <strong className="line-total">{money(product.price * quantity)}</strong>
              </li>
            ))}
          </ul>
          <dl className="totals">
            <div><dt>Subtotal</dt><dd>{money(subtotal)}</dd></div>
            <div><dt>Delivery charge</dt><dd>{deliveryCharge === 0 ? 'Free' : money(deliveryCharge)}</dd></div>
            <div className="totals__grand"><dt>Total</dt><dd>{money(totalAmount)}</dd></div>
          </dl>
          <p className="detail__meta">Final prices and delivery charges are verified on the server when placing your order.</p>
        </aside>
      </div>
    </Page>
  )
}

export function OrderDetailPage() {
  const { orderNumber } = useParams()
  const location = useLocation()
  const initialOrder = location.state?.order?.order_number === orderNumber ? location.state.order : null
  const [order, setOrder] = useState(initialOrder)
  const [loading, setLoading] = useState(!initialOrder)
  const [error, setError] = useState(null)

  const loadOrder = () => {
    setLoading(true)
    setError(null)
    api.getOrder(orderNumber)
      .then((data) => { setOrder(data); setLoading(false) })
      .catch((err) => { setError(err); setLoading(false) })
  }

  useEffect(() => {
    if (initialOrder) { setOrder(initialOrder); setLoading(false); setError(null); return }
    loadOrder()
  }, [orderNumber])

  if (loading) return <Page title="Order details"><Skeletons count={2} className="stack" /></Page>
  if (error) return <Page title="Order details"><Empty title="Order not found" text={error.message} action={<Button to="/orders">View orders</Button>} /></Page>
  if (!order) return <NotFound />

  return (
    <Page title={`Order ${order.order_number}`}>
      <div className="stack">
        <div className="card order-banner">
          <CheckCircle2 size={28} aria-hidden="true" />
          <div>
            <h2>Order placed successfully</h2>
            <p className="detail__meta">
              Order ID: <strong>{order.order_number}</strong> · Placed on {new Date(order.created_at).toLocaleString()}
            </p>
          </div>
          <span className="status-pill">{order.order_status}</span>
        </div>

        <div className="checkout">
          <section className="card checkout__summary stack">
            <h2>Items ordered ({order.items.length})</h2>
            <dl className="specs">
              {order.items.map((item) => (
                <div key={item.id} className="specs__row">
                  <dt>
                    <Link to={`/product/${item.product_id}`}>{item.product_name}</Link>
                    {item.product_code && <span className="detail__meta"> ({item.product_code})</span>}
                  </dt>
                  <dd>{item.quantity} × {money(item.unit_price)} = <strong>{money(item.subtotal)}</strong></dd>
                </div>
              ))}
            </dl>
            <dl className="totals">
              <div><dt>Subtotal</dt><dd>{money(order.subtotal)}</dd></div>
              <div><dt>Delivery charge</dt><dd>{order.delivery_charge === 0 ? 'Free' : money(order.delivery_charge)}</dd></div>
              <div className="totals__grand"><dt>Total amount</dt><dd>{money(order.total_amount)}</dd></div>
            </dl>
          </section>

          <aside className="card checkout__summary stack">
            <h2>Customer & payment details</h2>
            <dl className="specs">
              <div className="specs__row"><dt>Customer</dt><dd>{order.customer.full_name}</dd></div>
              <div className="specs__row"><dt>Mobile</dt><dd>{order.customer.mobile}</dd></div>
              <div className="specs__row"><dt>Email</dt><dd>{order.customer.email}</dd></div>
              <div className="specs__row"><dt>Address</dt><dd>{order.customer.address}, {order.customer.pincode}</dd></div>
              <div className="specs__row"><dt>Payment method</dt><dd>{order.payment.payment_method.replace(/_/g, ' ')}</dd></div>
              <div className="specs__row"><dt>Payment status</dt><dd><span className="status-pill">{order.payment.payment_status}</span></dd></div>
              <div className="specs__row"><dt>Transaction ref</dt><dd>{order.payment.transaction_reference ?? 'Offline / Pending'}</dd></div>
            </dl>
          </aside>
        </div>

        <div className="detail__actions">
          <Button to="/orders">View all orders</Button>
          <Button variant="ghost" to="/shop">Continue shopping</Button>
        </div>
      </div>
    </Page>
  )
}

export function OrdersPage() {
  const [orders, setOrders] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [lookup, setLookup] = useState('')
  const navigate = useNavigate()

  const load = () => {
    setLoading(true)
    setError(null)
    api.getOrders()
      .then((data) => { setOrders(data); setLoading(false) })
      .catch((err) => { setError(err); setLoading(false) })
  }

  useEffect(() => { load() }, [])

  const findOrder = (e) => {
    e.preventDefault()
    const code = lookup.trim()
    if (!code) return
    navigate(`/order/${encodeURIComponent(code)}`)
  }

  return (
    <Page title="Orders">
      <div className="stack">
        <form className="inline-form narrow-search" onSubmit={findOrder}>
          <input type="search" aria-label="Order number" placeholder="Enter order number (e.g. BE-20261223-...)" value={lookup} onChange={(e) => setLookup(e.target.value)} />
          <button className="btn btn--primary">Find order</button>
        </form>

        {loading ? <Skeletons count={3} className="stack" />
          : error ? <ErrorState retry={load} />
          : !orders?.length ? <Empty title="No orders yet" text="Click Order now on any product or in your cart to place an order." action={browse} />
          : (
            <ul className="stack">
              {orders.map((order) => (
                <li key={order.id} className="card order-card">
                  <div className="order-card__head">
                    <div>
                      <p><strong><Package size={16} aria-hidden="true" /> {order.order_number}</strong></p>
                      <p className="detail__meta">{order.customer.full_name} · {order.items.length} item(s) · {new Date(order.created_at).toLocaleString()}</p>
                    </div>
                    <div className="order-card__meta">
                      <span className="status-pill">{order.order_status}</span>
                      <strong>{money(order.total_amount)}</strong>
                      <Button variant="ghost" to={`/order/${encodeURIComponent(order.order_number)}`} state={{ order }}>View details</Button>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          )}
      </div>
    </Page>
  )
}

export function AccountPage() {
  const { user, logout } = useStore()
  return <Page title="Account"><div className="narrow stack">{user ? <><p>Signed in as {user.email}</p><Button to="/orders">My orders</Button><Button to="/wishlist" variant="ghost">My wishlist</Button><Button variant="ghost" onClick={logout}>Sign out</Button></> : <LoginForm />}</div></Page>
}
export function PolicyPage() {
  const { slug } = useParams()
  const policy = site.policies.find((p) => p.slug === slug)
  if (!policy) return <NotFound />
  return <Page title={policy.label}><p>Placeholder. Add your approved {policy.label.toLowerCase()} text here before launch.</p></Page>
}
export const NotFound = () => <Page title="Page not found"><Empty title="We can’t find that page" text="The link may be old." action={<Button to="/">Go home</Button>} /></Page>
