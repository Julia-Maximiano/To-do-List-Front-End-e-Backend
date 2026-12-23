
import { useId, useState } from 'react'

import { useAuth } from '../context/AuthContext'
import { taskService } from '../services/taskService'
import { Button } from './Button'
import { Input } from './Input'
import { Select } from './Select'

function TaskForm({ tarefaEmEdicao, aoSalvar, aoCancelar }) {
  const { usuario } = useAuth()

  const editando = !!tarefaEmEdicao

  const [titulo, setTitulo] = useState(tarefaEmEdicao?.titulo ?? '')
  const [prioridade, setPrioridade] = useState(
    tarefaEmEdicao?.prioridade ?? 'media'
  )
  const [prazo, setPrazo] = useState(tarefaEmEdicao?.prazo ?? '')
  const [erro, setErro] = useState('')
  const [enviando, setEnviando] = useState(false)

  const idBase = useId()

  async function aoSubmeter(event) {
    event.preventDefault()
    setErro('')

    if (!titulo.trim()) {
      setErro('Informe o título da tarefa.')
      return
    }

    const dados = {
      titulo: titulo.trim(),
      prioridade,
      prazo: prazo || null
    }

    setEnviando(true)

    try {
      if (editando) {
        await taskService.atualizar(tarefaEmEdicao.id, dados)
      } else {
        await taskService.criar({
          ...dados,
          usuarioId: usuario.id
        })

        setTitulo('')
        setPrioridade('media')
        setPrazo('')
      }

      aoSalvar()
    } catch (e) {
      setErro(e.message)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <form
      onSubmit={aoSubmeter}
      className="flex flex-col gap-4"
      noValidate
    >
      <Input
        label="Título"
        id={`${idBase}-titulo`}
        placeholder="O que você precisa fazer?"
        value={titulo}
        onChange={(event) => setTitulo(event.target.value)}
      />

      <div className="flex flex-col gap-4 md:flex-row md:*:flex-1">
        <Select
          label="Prioridade"
          id={`${idBase}-prioridade`}
          value={prioridade}
          onChange={(event) => setPrioridade(event.target.value)}
        >
          <option value="baixa">Baixa</option>
          <option value="media">Média</option>
          <option value="alta">Alta</option>
          <option value="urgente">Urgente</option>
        </Select>

        <Input
          label="Prazo (opcional)"
          id={`${idBase}-prazo`}
          type="date"
          value={prazo}
          onChange={(event) => setPrazo(event.target.value)}
        />
      </div>

      {erro ? (
        <p role="alert" className="text-danger text-sm">
          {erro}
        </p>
      ) : null}

      <div className="flex justify-end gap-3">
        {aoCancelar ? (
          <Button
            type="button"
            variant="ghost"
            onClick={aoCancelar}
          >
            Cancelar
          </Button>
        ) : null}

        <Button
          type="submit"
          variant="primary"
          disabled={enviando}
        >
          {enviando
            ? 'Salvando...'
            : editando
              ? 'Salvar alterações'
              : '+ Adicionar tarefa'}
        </Button>
      </div>
    </form>
  )
}

export { TaskForm }
