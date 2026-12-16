import { gerarId, ler, salvar } from './mockStorage'

function chaveDoUsuario(usuarioId) {
  return `tarefas:${usuarioId}`
}

function listarTarefas(usuarioId) {
  return ler(chaveDoUsuario(usuarioId), [])
}

function criarTarefa(usuarioId, titulo) {
  const tarefas = listarTarefas(usuarioId)
  const novaTarefa = {
    id: gerarId(),
    titulo: titulo.trim(),
    concluida: false,
    criadaEm: new Date().toISOString(),
  }

  salvar(chaveDoUsuario(usuarioId), [novaTarefa, ...tarefas])

  return novaTarefa
}

function alterarTarefa(usuarioId, tarefaId) {
  const tarefas = listarTarefas(usuarioId).map((tarefa) =>
    tarefa.id === tarefaId
      ? { ...tarefa, concluida: !tarefa.concluida }
      : tarefa,
  )

  salvar(chaveDoUsuario(usuarioId), tarefas)

  return tarefas
}

function removerTarefa(usuarioId, tarefaId) {
  const tarefas = listarTarefas(usuarioId).filter((tarefa) => tarefa.id !== tarefaId)
  salvar(chaveDoUsuario(usuarioId), tarefas)

  return tarefas
}

export { listarTarefas, criarTarefa, alterarTarefa, removerTarefa }
