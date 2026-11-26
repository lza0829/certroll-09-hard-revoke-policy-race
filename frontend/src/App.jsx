import React from 'react'
import { NavLink, Route, Routes } from 'react-router-dom'
import Radar from './pages/Radar'
import CertBook from './pages/CertBook'
import Renewals from './pages/Renewals'
import Grace from './pages/Grace'
import Probes from './pages/Probes'
import Revoke from './pages/Revoke'
import Align from './pages/Align'
import Rules from './pages/Rules'

const links = [
  ['/', '到期雷达'],
  ['/证本', '证本'],
  ['/换证单', '换证单'],
  ['/双证宽限', '双证宽限'],
  ['/握手探针', '握手探针'],
  ['/吊销痕', '吊销痕'],
  ['/对齐核读', '对齐核读'],
  ['/簿规', '簿规'],
]

export default function App() {
  return (
    <div className="stage">
      <aside className="seal-col" aria-hidden="true">
        <div className="wax" />
        <p className="seal-caption">证</p>
      </aside>
      <div className="paper">
        <header className="hero">
          <h1 className="brand">证更簿</h1>
          <p className="tag">TLS 到期探测 · 双证宽限 · 旧证吊销</p>
        </header>
        <nav className="tabs">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => (isActive ? 'on' : '')}>
              {label}
            </NavLink>
          ))}
        </nav>
        <main className="pane">
          <Routes>
            <Route path="/" element={<Radar />} />
            <Route path="/证本" element={<CertBook />} />
            <Route path="/换证单" element={<Renewals />} />
            <Route path="/双证宽限" element={<Grace />} />
            <Route path="/握手探针" element={<Probes />} />
            <Route path="/吊销痕" element={<Revoke />} />
            <Route path="/对齐核读" element={<Align />} />
            <Route path="/簿规" element={<Rules />} />
          </Routes>
        </main>
      </div>
      <footer className="copper">证更簿 · 站点证书轮换现场</footer>
    </div>
  )
}
