
import { AlertTriangle } from 'lucide-react'

import { Card } from '../components/Card'
import { EmptyState } from '../components/EmptyState'
import { TaskForm } from '../components/TaskForm'
import { TaskList } from '../components/TaskList'
import { useTasks } from '../hooks/useTasks'

function TasksPage() {
  const {
    tasks,
    carregando,
    erro,
    recarregar
  } = useTasks()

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
        temFiltroAtivo={false}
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

      {conteudo}
    </div>
  )
}

export { TasksPage }
