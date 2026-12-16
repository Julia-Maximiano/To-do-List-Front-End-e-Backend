import { Navigate, Outlet, useLocation } from 'react-router-dom'

import { useAuth } from '../../context/AuthContext'

function RequireAuth() {
  const { usuario, carregando } = useAuth()
  const localizacao = useLocation()

  if (carregando) {
    return <p className="loading-screen">Carregando...</p>
  }

  if (!usuario) {
    return <Navigate to="/login" replace state={{ from: localizacao }} />
  }

  return <Outlet />
}

export { RequireAuth }
