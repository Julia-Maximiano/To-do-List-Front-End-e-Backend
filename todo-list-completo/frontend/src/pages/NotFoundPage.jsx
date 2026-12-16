import { Link } from 'react-router-dom'

function NotFoundPage() {
  return (
    <main className="form-page">
      <section className="card form-card">
        <h1>Página não encontrada</h1>
        <p className="muted">O endereço que você tentou acessar não existe.</p>
        <Link className="button button-primary" to="/">Voltar ao início</Link>
      </section>
    </main>
  )
}

export { NotFoundPage }
