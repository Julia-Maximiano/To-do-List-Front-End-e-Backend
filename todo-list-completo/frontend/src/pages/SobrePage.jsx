function SobrePage() {
  return (
    <section className="about-page">
      <p className="eyebrow">Sobre o projeto</p>
      <h1>Organização sem complicação.</h1>
      <p>
        O ToDo List é uma aplicação educacional criada para praticar desenvolvimento web.
        Ela reúne cadastro, login, armazenamento de dados, rotas protegidas e gerenciamento de tarefas.
      </p>
      <div className="about-list">
        <article><strong>Interface</strong><span>React e componentes reutilizáveis.</span></article>
        <article><strong>Autenticação</strong><span>Context API e sessão persistida no navegador.</span></article>
        <article><strong>Acessibilidade</strong><span>Navegação por teclado e modal com controle de foco.</span></article>
      </div>
    </section>
  )
}

export { SobrePage }
