import { Link } from 'react-router-dom'
import { site } from '../config/site'
import { api } from '../services/api'
import { useData } from '../state/useData'
import { Logo } from './Header'

export function Footer() {
  const { data: categories } = useData(api.getCategories)
  const col = (title, children) => <div><h2>{title}</h2><ul>{children}</ul></div>
  return (
    <footer className="footer">
      <div className="container footer__grid">
        <div><Logo /><p>{site.tagline}</p></div>
        {col('Quick links', site.nav.map((l) => <li key={l.to}><Link to={l.to}>{l.label}</Link></li>))}
        {col('Categories', categories?.map((c) => <li key={c.id}><Link to={`/category/${c.id}`}>{c.name}</Link></li>))}
        {col('Policies', site.policies.map((p) => <li key={p.slug}><Link to={`/policy/${p.slug}`}>{p.label}</Link></li>))}
        {col('Contact', <>
          <li><a href={`mailto:${site.contact.email}`}>{site.contact.email}</a></li>
          <li><a href={`tel:${site.contact.phone.replace(/\s/g, '')}`}>{site.contact.phone}</a></li>
          <li>{site.contact.address}</li>
          <li className="social">{site.social.map((s) => <a key={s.label} href={s.href}>{s.label}</a>)}</li>
        </>)}
      </div>
      <p className="container footer__copy">© {new Date().getFullYear()} {site.name}. All rights reserved.</p>
    </footer>
  )
}
