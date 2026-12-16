import { Outlet } from 'react-router-dom'

import { Header } from './Header'

function PublicLayout() {
  return (
    <div className="public-layout">
      <Header />
      <main className="public-main">
        <Outlet />
      </main>
      <footer className="site-footer">
        <span>ToDo List</span>
        <span>Um jeito simples de organizar sua rotina.</span>
      </footer>
    </div>
  )
}

export { PublicLayout }
