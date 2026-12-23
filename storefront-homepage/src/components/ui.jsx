import { useEffect, useRef } from 'react'
import { Link } from 'react-router-dom'
import { X } from 'lucide-react'

export function Button({ to, variant = 'primary', className = '', ...props }) {
  const cls = `btn btn--${variant} ${className}`
  return to ? <Link to={to} className={cls} {...props} /> : <button type="button" className={cls} {...props} />
}

export const IconButton = ({ label, badge, children, className = '', ...props }) => (
  <button type="button" className={`icon-btn ${className}`} aria-label={badge ? `${label}, ${badge} items` : label} {...props}>
    {children}{badge > 0 && <span className="count" aria-hidden="true">{badge}</span>}
  </button>
)

export const Section = ({ title, action, children, id }) => (
  <section className="section container" aria-labelledby={id}>
    <div className="section__head"><h2 id={id}>{title}</h2>{action}</div>
    {children}
  </section>
)

export const Skeletons = ({ count, className }) => (
  <div className={className} role="status" aria-label="Loading">
    {Array.from({ length: count }, (_, i) => <div key={i} className="skeleton" />)}
  </div>
)

export const Empty = ({ title, text, action }) => (
  <div className="empty"><h3>{title}</h3><p>{text}</p>{action}</div>
)

export const ErrorState = ({ retry }) => (
  <Empty title="Something went wrong" text="We could not load this. Check your connection and try again." action={<Button onClick={retry}>Try again</Button>} />
)

/** Native modal dialog: focus trapping and Escape come from the browser. */
export function Dialog({ open, onClose, title, variant, children }) {
  const ref = useRef(null)
  useEffect(() => {
    const d = ref.current
    if (open && !d.open) d.showModal()
    if (!open && d.open) d.close()
  }, [open])
  return (
    <dialog ref={ref} className={`dialog dialog--${variant}`} aria-label={title}
      onCancel={(e) => { e.preventDefault(); onClose() }}
      onClick={(e) => e.target === ref.current && onClose()}>
      {open && (
        <div className="dialog__body">
          <div className="dialog__head"><h2>{title}</h2><IconButton label="Close" onClick={onClose} autoFocus><X /></IconButton></div>
          {children}
        </div>
      )}
    </dialog>
  )
}
