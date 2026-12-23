import { Link } from 'react-router-dom'
import { Heart, Star, ShoppingCart, ShoppingBag } from 'lucide-react'
import { useStore } from '../state/store'
import { discount, money } from '../services/catalog'
import { Button, IconButton } from './ui'

export const Price = ({ product }) => (
  <p className="price">
    <strong>{money(product.price)}</strong>
    {discount(product) > 0 && <s><span className="sr-only">Original price </span>{money(product.originalPrice)}</s>}
  </p>
)

export function ProductCard({ product, cta }) {
  const { add, wishlist, toggleWish } = useStore()
  const wished = wishlist.includes(product.id)
  const off = discount(product)
  return (
    <article className="card product">
      <div className="product__media">
        <img src={product.image} alt={product.name} loading="lazy" width="400" height="400" />
        {off > 0 && <span className="badge">{off}% off</span>}
        <IconButton className="product__wish" label={`${wished ? 'Remove from' : 'Add to'} wishlist: ${product.name}`} aria-pressed={wished} onClick={() => toggleWish(product.id)}>
          <Heart size={18} fill={wished ? 'currentColor' : 'none'} />
        </IconButton>
      </div>
      {product.brand && <p className="product__brand">{product.brand}</p>}
      <h3 className="product__name"><Link to={`/product/${product.id}`} className="stretched">{product.name}</Link></h3>
      <p className="rating">{product.rating != null && <><Star size={14} fill="currentColor" aria-hidden="true" /> {product.rating}<span className="sr-only"> out of 5</span></>}</p>
      <Price product={product} />
      {cta && <Button variant="ghost" to={`/product/${product.id}`} className="above">{cta}<span className="sr-only">: {product.name}</span></Button>}
      <div className="product__actions above">
        <Button variant="ghost" onClick={() => add(product)} aria-label={`Add to cart: ${product.name}`}><ShoppingCart size={16} aria-hidden="true" /> <span>Add<span className="hide-mobile"> to cart</span></span></Button>
        <Button variant="accent" to={`/checkout?product=${encodeURIComponent(product.id)}&qty=1`} aria-label={`Order now: ${product.name}`}><ShoppingBag size={16} aria-hidden="true" /> <span>Order now</span></Button>
      </div>
    </article>
  )
}

export const ProductGrid = ({ products, cta }) => (
  <div className="grid-products">{products.map((p) => <ProductCard key={p.id} product={p} cta={cta} />)}</div>
)

export const CategoryCard = ({ category }) => (
  <Link to={`/category/${category.id}`} className="card category">
    <img src={category.image} alt="" loading="lazy" width="400" height="400" />
    <span>{category.name}</span>
  </Link>
)
