import { createRoot } from 'react-dom/client'
import { HashRouter } from 'react-router-dom'
import { applyTheme } from './config/applyTheme'
import { site } from './config/site'
import { StoreProvider } from './state/store'
import App from './App'
import './styles/global.css'

applyTheme()
document.title = site.name
createRoot(document.getElementById('root')).render(
  <HashRouter><StoreProvider><App /></StoreProvider></HashRouter>,
)
