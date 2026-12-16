import { Outlet } from 'react-router-dom'

import { Sidebar } from './Sidebar'

function AuthenticatedLayout() {
  return (
    <div className="app-shell">
      <Sidebar />
      <main className="app-content">
        <Outlet />
      </main>
    </div>
  )
}

export { AuthenticatedLayout }
