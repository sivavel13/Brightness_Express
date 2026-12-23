import { useEffect } from 'react'
import { Route, Routes, useLocation } from 'react-router-dom'
import { AnnouncementBar, BottomNav, Header } from './components/Header'
import { Footer } from './components/Footer'
import { Overlays } from './components/overlays'
import * as P from './pages/pages'

export default function App() {
  const { pathname } = useLocation()
  useEffect(() => { window.scrollTo(0, 0) }, [pathname])
  return (
    <>
      <a href="#main" className="skip" onClick={(e) => { e.preventDefault(); document.getElementById('main').focus() }}>Skip to content</a>
      <AnnouncementBar />
      <Header />
      <main id="main" tabIndex={-1}>
        <Routes>
          <Route path="/" element={<P.HomePage />} />
          <Route path="/shop" element={<P.ShopPage />} />
          <Route path="/offers" element={<P.OffersPage />} />
          <Route path="/categories" element={<P.CategoriesPage />} />
          <Route path="/category/:id" element={<P.CategoryPage />} />
          <Route path="/product/:id" element={<P.ProductPage />} />
          <Route path="/search" element={<P.SearchPage />} />
          <Route path="/wishlist" element={<P.WishlistPage />} />
          <Route path="/account" element={<P.AccountPage />} />
          <Route path="/cart" element={<P.CartPage />} />
          <Route path="/checkout" element={<P.CheckoutPage />} />
          <Route path="/orders" element={<P.OrdersPage />} />
          <Route path="/order/:orderNumber" element={<P.OrderDetailPage />} />
          <Route path="/policy/:slug" element={<P.PolicyPage />} />
          <Route path="*" element={<P.NotFound />} />
        </Routes>
      </main>
      <Footer />
      <BottomNav />
      <Overlays />
    </>
  )
}
