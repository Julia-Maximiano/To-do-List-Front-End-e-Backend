import { Link } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'
import { useEffect, useState } from 'react'
import { listarTarefas } from '../services/tarefaService'

function DashboardPage() {
  const { usuario } = useAuth()
  const [tarefas, setTarefas] = useState([])

  useEffect(() => {
    setTarefas(listarTarefas(usuario.id))
  }, [usuario.id])

  const concluidas = tarefas.filter((tarefa) => tarefa.concluida).length
  const pendentes = tarefas.length - concluidas

  return (
    <section className="page-wrap">
      <div className="page-heading">
        <p className="eyebrow">Seu espaço</p>
        <h1>Olá, {usuario.nome.split(' ')[0]}!</h1>
        <p className="muted">Aqui está um resumo da sua rotina.</p>
      </div>

      <div className="stats-grid">
        <article className="stat-card"><span>Total de tarefas</span><strong>{tarefas.length}</strong></article>
        <article className="stat-card"><span>Pendentes</span><strong>{pendentes}</strong></article>
        <article className="stat-card"><span>Concluídas</span><strong>{concluidas}</strong></article>
      </div>

      <div className="dashboard-callout">
        <div>
          <h2>Pronto para continuar?</h2>
          <p className="muted">Adicione uma tarefa ou atualize seu progresso.</p>
        </div>
        <Link className="button button-primary" to="/tasks">Ver minhas tarefas</Link>
      </div>
    </section>
  )
}

export { DashboardPage }
