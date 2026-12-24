
import { useEffect, useState } from 'react'

import { taskService } from '../services/taskService'

function useTasks(filtros = {}) {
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

  const termo = busca.trim()
  const buscaEfetiva = termo.length >= 3 ? termo : ''

  useEffect(() => {
    let cancelado = false

    setCarregando(true)
    setErro(null)

    taskService
      .listar({
        busca: buscaEfetiva,
        status,
        prioridade,
        ordenarPor,
      })
      .then((lista) => {
        if (!cancelado) {
          setTasks(lista)
        }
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
    buscaEfetiva,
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
