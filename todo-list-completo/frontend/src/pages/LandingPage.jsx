import { Link } from 'react-router-dom'

function LandingPage() {
  return (
    <div className="landing-page">
      <section className="hero">
        <p className="eyebrow">Menos bagunça, mais foco</p>
        <h1>Suas tarefas em ordem. Sua cabeça mais leve.</h1>
        <p className="hero-text">
          Um espaço simples para planejar o dia, acompanhar prioridades e perceber o que você já conquistou.
        </p>
        <div className="hero-actions">
          <Link className="button button-primary" to="/cadastro">Começar agora</Link>
          <Link className="button button-light" to="/sobre">Conhecer o projeto</Link>
        </div>
        <div className="hero-note">Gratuito para começar · Fácil de usar · Feito para sua rotina</div>
      </section>

      <section className="feature-grid" aria-label="Funcionalidades">
        <article className="feature-card">
          <span className="feature-number">01</span>
          <h2>Organize</h2>
          <p>Junte suas tarefas em um só lugar e pare de depender da memória.</p>
        </article>
        <article className="feature-card">
          <span className="feature-number">02</span>
          <h2>Priorize</h2>
          <p>Saiba o que merece sua atenção primeiro e avance no seu ritmo.</p>
        </article>
        <article className="feature-card">
          <span className="feature-number">03</span>
          <h2>Acompanhe</h2>
          <p>Marque o que concluiu e visualize seu progresso ao longo do dia.</p>
        </article>
      </section>

      <section className="callout">
        <div>
          <p className="eyebrow">Um passo de cada vez</p>
          <h2>Comece com uma tarefa. O resto vem depois.</h2>
        </div>
        <Link className="button button-primary" to="/cadastro">Criar minha conta</Link>
      </section>
    </div>
  )
}

export { LandingPage }
