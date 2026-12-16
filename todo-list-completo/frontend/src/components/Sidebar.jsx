import { NavLink, useNavigate } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'

function Sidebar() {
  const { usuario, logout } = useAuth()
  const navegar = useNavigate()

  function sair() {
    logout()
    navegar('/login', { replace: true })
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">ToDo List<span>.</span></div>
      <div className="sidebar-user">
        <div className="avatar">{usuario?.nome?.charAt(0).toUpperCase()}</div>
        <div>
          <strong>{usuario?.nome}</strong>
          <small>Minha conta</small>
        </div>
      </div>
      <nav aria-label="Menu da área logada" className="sidebar-nav">
        <NavLink to="/dashboard">Painel</NavLink>
        <NavLink to="/tasks">Tarefas</NavLink>
      </nav>
      <button type="button" className="logout-button" onClick={sair}>Sair da conta</button>
    </aside>
  )
}

export { Sidebar }
