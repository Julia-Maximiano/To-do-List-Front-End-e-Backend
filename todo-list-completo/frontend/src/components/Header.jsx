import { Link, NavLink } from 'react-router-dom'

function Header() {
  return (
    <header className="site-header">
      <Link className="brand" to="/">ToDo List<span>.</span></Link>
      <nav aria-label="Navegação principal" className="header-nav">
        <NavLink to="/" end>Início</NavLink>
        <NavLink to="/sobre">Sobre</NavLink>
        <NavLink to="/login">Entrar</NavLink>
        <NavLink to="/cadastro" className="nav-highlight">Criar conta</NavLink>
      </nav>
    </header>
  )
}

export { Header }
