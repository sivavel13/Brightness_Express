import { Star } from 'lucide-react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { api } from '../services/api'
import { onOffer, search } from '../services/catalog'
import { site } from '../config/site'
import { useData } from '../state/useData'
import { useStore } from '../state/store'
import { Button, Empty, ErrorState, Skeletons } from '../components/ui'
import { Price, ProductGrid } from '../components/cards'
import { CartLines, LoginForm } from '../components/overlays'
import { SearchForm } from '../components/Header'
import { Categories, Featured, Hero, Newsletter, Offers, WhyUs } from '../sections/Home'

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
  if (loading) return <Page title="Loading…"><Skeletons count={1} className="narrow" /></Page>
  if (error) return <ErrorState retry={retry} />
  const p = data.find((x) => x.id === id)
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
        <div className="detail__actions">
          <Button onClick={() => add(p)}>Add to cart</Button>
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
export const CartPage = () => (
  <Page title="Cart"><div className="narrow stack"><CartLines /><p>Checkout is not part of this build.</p><Button to="/shop" variant="ghost">Continue shopping</Button></div></Page>
)
export function AccountPage() {
  const { user, logout } = useStore()
  return <Page title="Account"><div className="narrow stack">{user ? <><p>Signed in as {user.email}</p><Button to="/wishlist">My wishlist</Button><Button variant="ghost" onClick={logout}>Sign out</Button></> : <LoginForm />}</div></Page>
}
export function PolicyPage() {
  const { slug } = useParams()
  const policy = site.policies.find((p) => p.slug === slug)
  if (!policy) return <NotFound />
  return <Page title={policy.label}><p>Placeholder. Add your approved {policy.label.toLowerCase()} text here before launch.</p></Page>
}
export const NotFound = () => <Page title="Page not found"><Empty title="We can’t find that page" text="The link may be old." action={<Button to="/">Go home</Button>} /></Page>
