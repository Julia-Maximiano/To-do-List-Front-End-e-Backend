import { useEffect, useState } from 'react'

import { useAuth } from '../context/AuthContext'
import { Button } from '../components/Button'
import {
  alterarTarefa,
  criarTarefa,
  listarTarefas,
  removerTarefa,
} from '../services/tarefaService'

function TasksPage() {
  const { usuario } = useAuth()
  const [tarefas, setTarefas] = useState([])
  const [titulo, setTitulo] = useState('')
  const [filtro, setFiltro] = useState('todas')
  const [erro, setErro] = useState('')

  useEffect(() => {
    setTarefas(listarTarefas(usuario.id))
  }, [usuario.id])

  function adicionar(evento) {
    evento.preventDefault()
    setErro('')

    if (!titulo.trim()) {
      setErro('Digite o nome da tarefa.')
      return
    }

    criarTarefa(usuario.id, titulo)
    setTarefas(listarTarefas(usuario.id))
    setTitulo('')
  }

  function alternar(id) {
    setTarefas(alterarTarefa(usuario.id, id))
  }

  function excluir(id) {
    setTarefas(removerTarefa(usuario.id, id))
  }

  const tarefasVisiveis = tarefas.filter((tarefa) => {
    if (filtro === 'pendentes') return !tarefa.concluida
    if (filtro === 'concluidas') return tarefa.concluida
    return true
  })

  return (
    <section className="page-wrap">
      <div className="page-heading">
        <p className="eyebrow">Organize seu dia</p>
        <h1>Minhas tarefas</h1>
        <p className="muted">Anote o que precisa ser feito e avance uma coisa de cada vez.</p>
      </div>

      <form className="task-form" onSubmit={adicionar}>
        <label className="sr-only" htmlFor="nova-tarefa">Nova tarefa</label>
        <input id="nova-tarefa" value={titulo} onChange={(e) => setTitulo(e.target.value)} placeholder="Ex.: estudar para a prova" />
        <Button type="submit">Adicionar tarefa</Button>
      </form>

      {erro && <p className="message error" role="alert">{erro}</p>}

      <div className="filter-row" aria-label="Filtrar tarefas">
        <button type="button" className={filtro === 'todas' ? 'filter active' : 'filter'} onClick={() => setFiltro('todas')}>Todas</button>
        <button type="button" className={filtro === 'pendentes' ? 'filter active' : 'filter'} onClick={() => setFiltro('pendentes')}>Pendentes</button>
        <button type="button" className={filtro === 'concluidas' ? 'filter active' : 'filter'} onClick={() => setFiltro('concluidas')}>Concluídas</button>
      </div>

      <ul className="task-list">
        {tarefasVisiveis.map((tarefa) => (
          <li key={tarefa.id} className={tarefa.concluida ? 'task-item completed' : 'task-item'}>
            <label className="task-label">
              <input type="checkbox" checked={tarefa.concluida} onChange={() => alternar(tarefa.id)} />
              <span>{tarefa.titulo}</span>
            </label>
            <button type="button" className="delete-button" onClick={() => excluir(tarefa.id)} aria-label={`Excluir ${tarefa.titulo}`}>Excluir</button>
          </li>
        ))}
      </ul>

      {tarefasVisiveis.length === 0 && (
        <div className="empty-state">
          <strong>Nenhuma tarefa por aqui.</strong>
          <span>Adicione uma tarefa ou escolha outro filtro.</span>
        </div>
      )}
    </section>
  )
}

export { TasksPage }
