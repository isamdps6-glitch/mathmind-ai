import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App'
import { StudentProvider } from './context/StudentContext'
import './index.css'
import { AccountGate } from './context/AccountContext'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <AccountGate><StudentProvider>
        <App />
      </StudentProvider></AccountGate>
    </BrowserRouter>
  </React.StrictMode>,
)
