import { AlertTriangle } from 'lucide-react'
import { useState } from 'react'

import { Card } from '../components/Card'
import { EmptyState } from '../components/EmptyState'
import { TaskFilters } from '../components/TaskFilters'
import { TaskForm } from '../components/TaskForm'
import { TaskList } from '../components/TaskList'
import { useTasks } from '../hooks/useTasks'

const FILTROS_INICIAIS = {
  busca: '',
  status: 'todas',
  prioridade: 'todas',
  ordenarPor: 'recente',
}

function TasksPage() {
  const [filtros, setFiltros] = useState(FILTROS_INICIAIS)

  const {
    tasks,
    carregando,
    erro,
    recarregar,
  } = useTasks(filtros)

  function aoMudarFiltros(patch) {
    setFiltros((atual) => ({
      ...atual,
      ...patch,
    }))
  }

  const temFiltroAtivo =
    filtros.busca.trim().length >= 3 ||
    filtros.status !== 'todas' ||
    filtros.prioridade !== 'todas'

  let conteudo

  if (carregando) {
    conteudo = (
      <p className="text-center text-on-surface-muted p-6">
        Carregando tarefas...
      </p>
    )
  } else if (erro) {
    conteudo = (
      <div role="alert">
        <EmptyState
          icon={AlertTriangle}
          title="Algo deu errado"
          description="Não foi possível carregar as tarefas."
          actionLabel="Tentar novamente"
          onAction={recarregar}
        />
      </div>
    )
  } else {
    conteudo = (
      <TaskList
        tasks={tasks}
        temFiltroAtivo={temFiltroAtivo}
        onAlterada={recarregar}
      />
    )
  }

  return (
    <div className="w-full max-w-narrow mx-auto px-4 py-8 flex flex-col gap-6">
      <div>
        <p className="text-on-surface-muted">
          Mantenha sua produtividade em dia
        </p>
      </div>

      <Card>
        <TaskForm aoSalvar={recarregar} />
      </Card>

      <Card>
        <TaskFilters
          filtros={filtros}
          onChangeFiltros={aoMudarFiltros}
        />
      </Card>

      {conteudo}
    </div>
  )
}

export { TasksPage }
