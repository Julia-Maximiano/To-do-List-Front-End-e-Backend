
import { useEffect, useState } from 'react'

import { useAuth } from '../context/AuthContext'
import { taskService } from '../services/taskService'

const PESO_PRIORIDADE = {
  urgente: 0,
  alta: 1,
  media: 2,
  baixa: 3,
}

function ordenar(tasks, ordenarPor) {
  const copia = [...tasks]

  if (ordenarPor === 'prazo') {
    return copia.sort((a, b) => {
      if (!a.prazo) return 1
      if (!b.prazo) return -1

      return new Date(a.prazo) - new Date(b.prazo)
    })
  }

  if (ordenarPor === 'prioridade') {
    return copia.sort(
      (a, b) =>
        PESO_PRIORIDADE[a.prioridade] -
        PESO_PRIORIDADE[b.prioridade]
    )
  }

  return copia.sort(
    (a, b) =>
      new Date(b.criadoEm) - new Date(a.criadoEm)
  )
}

function useTasks(filtros = {}) {
  const { usuario } = useAuth()

  const {
    busca = '',
    status = 'todas',
    prioridade = 'todas',
    ordenarPor = 'recente',
  } = filtros

  const [tasks, setTasks] = useState([])
  const [carregando, setCarregando] = useState(true)
  const [erro, setErro] = useState(null)
  const [tentativa, setTentativa] = useState(0)

  useEffect(() => {
    let cancelado = false

    setCarregando(true)
    setErro(null)

    taskService
      .listarPorUsuario(usuario.id)
      .then((lista) => {
        if (cancelado) return

        const termo = busca.trim().toLowerCase()

        const filtradas = lista.filter((task) => {
          const bateBusca =
            termo.length < 3 ||
            task.titulo.toLowerCase().includes(termo)

          const bateStatus =
            status === 'todas' ||
            task.status === status

          const batePrioridade =
            prioridade === 'todas' ||
            task.prioridade === prioridade

          return bateBusca && bateStatus && batePrioridade
        })

        setTasks(ordenar(filtradas, ordenarPor))
      })
      .catch((e) => {
        if (!cancelado) {
          setErro(e)
        }
      })
      .finally(() => {
        if (!cancelado) {
          setCarregando(false)
        }
      })

    return () => {
      cancelado = true
    }
  }, [
    usuario.id,
    busca,
    status,
    prioridade,
    ordenarPor,
    tentativa,
  ])

  function recarregar() {
    setTentativa((atual) => atual + 1)
  }

  return {
    tasks,
    carregando,
    erro,
    recarregar,
  }
}

export { useTasks }
