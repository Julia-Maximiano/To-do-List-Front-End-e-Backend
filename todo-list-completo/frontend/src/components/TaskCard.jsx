
import { AlertTriangle, Calendar, Pencil, Trash2 } from 'lucide-react'
import { useState } from 'react'

import { taskService } from '../services/taskService'
import { estaAtrasada, formatarPrazo } from '../utils/tasks'
import { Button } from './Button'
import { Modal } from './Modal'
import { PriorityBadge } from './PriorityBadge'
import { TaskForm } from './TaskForm'

function TaskCard({ task, onAlterada }) {
  const [editando, setEditando] = useState(false)
  const [confirmandoExclusao, setConfirmandoExclusao] = useState(false)
  const [alternando, setAlternando] = useState(false)
  const [excluindo, setExcluindo] = useState(false)
  const [erro, setErro] = useState(null)

  const concluida = task.status === 'concluida'
  const atrasada = estaAtrasada(task)

  async function aoAlternarStatus() {
    setErro(null)
    setAlternando(true)

    try {
      await taskService.atualizar(task.id, {
        status: concluida ? 'pendente' : 'concluida'
      })

      onAlterada()
    } catch (e) {
      setErro(e.message)
    } finally {
      setAlternando(false)
    }
  }

  async function aoConfirmarExclusao() {
    setErro(null)
    setExcluindo(true)

    try {
      await taskService.remover(task.id)

      setConfirmandoExclusao(false)
      onAlterada()
    } catch (e) {
      setErro(e.message)
    } finally {
      setExcluindo(false)
    }
  }

  return (
    <div
      className={`bg-surface border border-outline rounded-lg shadow-lg p-4 ${
        concluida ? 'opacity-60' : ''
      }`}
    >
      <div className="flex items-center gap-4">
        <input
          type="checkbox"
          checked={concluida}
          onChange={aoAlternarStatus}
          disabled={alternando}
          aria-label={concluida ? 'Reabrir tarefa' : 'Concluir tarefa'}
        />

        <div className="flex-1 min-w-0 flex flex-col gap-2">
          <span
            className={`text-md font-medium break-words ${
              concluida
                ? 'line-through text-on-surfacemuted'
                : 'text-on-surface'
            }`}
          >
            {task.titulo}
          </span>

          <div className="flex flex-wrap items-center gap-2">
            <PriorityBadge prioridade={task.prioridade} />

            {task.prazo ? (
              <span
                className={`inline-flex items-center gap-1 text-xs ${
                  atrasada
                    ? 'text-danger font-semibold'
                    : 'text-on-surface-muted'
                }`}
              >
                {atrasada ? (
                  <AlertTriangle
                    size={14}
                    className="shrink-0"
                    aria-hidden="true"
                  />
                ) : (
                  <Calendar
                    size={14}
                    className="shrink-0"
                    aria-hidden="true"
                  />
                )}

                {formatarPrazo(task.prazo)}
              </span>
            ) : null}
          </div>
        </div>

        <button
          type="button"
          onClick={() => setEditando(true)}
          aria-label="Editar tarefa"
          className="p-2"
        >
          <Pencil size={18} />
        </button>

        <button
          type="button"
          onClick={() => setConfirmandoExclusao(true)}
          aria-label="Excluir tarefa"
          className="p-2"
        >
          <Trash2 size={18} />
        </button>
      </div>

      {erro ? (
        <p className="mt-2 text-danger text-sm">
          {erro}
        </p>
      ) : null}

      <Modal
        onClose={() => setEditando(false)}
        title="Editar tarefa"
      >
        <TaskForm
          tarefaEmEdicao={task}
          aoSalvar={() => {
            setEditando(false)
            onAlterada()
          }}
          aoCancelar={() => setEditando(false)}
        />
      </Modal>

      <Modal
        onClose={() => setConfirmandoExclusao(false)}
        title="Excluir tarefa"
      >
        <p>
          Tem certeza que deseja excluir <strong>{task.titulo}</strong>?
          Essa ação não pode ser desfeita.
        </p>

        <div className="flex justify-end gap-2 mt-4">
          <Button
            onClick={() => setConfirmandoExclusao(false)}
          >
            Cancelar
          </Button>

          <Button
            onClick={aoConfirmarExclusao}
            disabled={excluindo}
          >
            {excluindo ? 'Excluindo...' : 'Excluir'}
          </Button>
        </div>
      </Modal>
    </div>
  )
}

export { TaskCard }
