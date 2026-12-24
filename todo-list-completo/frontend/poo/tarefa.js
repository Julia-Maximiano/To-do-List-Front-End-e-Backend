
class TituloInvalidoError extends Error {
  constructor(mensagem = 'Informe o título da tarefa.') {
    super(mensagem)
    this.name = 'TituloInvalidoError'
  }
}

class Tarefa {
  #titulo
  #prioridade
  #status
  #concluidoEm

  constructor(titulo, prioridade = 'media') {
    if (!titulo.trim()) {
      throw new TituloInvalidoError()
    }

    this.#titulo = titulo.trim()
    this.#prioridade = prioridade
    this.#status = 'pendente'
    this.#concluidoEm = null
  }

  get titulo() {
    return this.#titulo
  }

  get prioridade() {
    return this.#prioridade
  }

  get status() {
    return this.#status
  }

  get concluidoEm() {
    return this.#concluidoEm
  }

  get estaConcluida() {
    return this.#status === 'concluida'
  }

  concluir() {
    if (this.estaConcluida) return

    this.#status = 'concluida'
    this.#concluidoEm = new Date().toISOString()
  }

  reabrir() {
    this.#status = 'pendente'
    this.#concluidoEm = null
  }

  toString() {
    return `[${this.#status}] ${this.#titulo} (${this.#prioridade})`
  }

  toJSON() {
    return {
      titulo: this.#titulo,
      prioridade: this.#prioridade,
      status: this.#status,
      concluidoEm: this.#concluidoEm,
    }
  }
}

class TarefaComPrazo extends Tarefa {
  #prazo

  constructor(titulo, prioridade, prazo) {
    super(titulo, prioridade)
    this.#prazo = prazo
  }

  get prazo() {
    return this.#prazo
  }

  estaAtrasada() {
    if (this.estaConcluida) return false

    const hoje = new Date()
    hoje.setHours(0, 0, 0, 0)

    return new Date(`${this.#prazo}T00:00:00`) < hoje
  }

  toString() {
    const atraso = this.estaAtrasada()
      ? ' — ATRASADA'
      : ''

    return `${super.toString()} — prazo ${this.#prazo}${atraso}`
  }
}

// Exemplos de utilização

const estudar = new Tarefa('  Estudar React  ', 'alta')
const pao = new Tarefa('Comprar pão')

console.log(estudar.titulo)
console.log(pao.prioridade)
console.log(estudar.estaConcluida)

try {
  estudar.titulo = 'Outro título'
} catch (e) {
  console.log('Não deu para trocar:', e.message)
}

console.log(JSON.stringify([estudar, pao]))

estudar.concluir()

const primeiraData = estudar.concluidoEm

estudar.concluir()

console.log(estudar.status, primeiraData === estudar.concluidoEm)

estudar.reabrir()

console.log(estudar.status, estudar.concluidoEm)

const proposta = new TarefaComPrazo(
  'Revisar proposta do cliente',
  'urgente',
  '2026-01-05'
)

console.log(
  proposta instanceof TarefaComPrazo,
  proposta instanceof Tarefa
)

console.log(proposta.titulo, proposta.estaAtrasada())

const lista = [pao, proposta]

lista.forEach((tarefa) => {
  console.log(tarefa.toString())
})

try {
  new Tarefa('   ')
} catch (e) {
  console.log(e.name, '-', e.message)

  console.log(
    e instanceof TituloInvalidoError,
    e instanceof Error
  )
}

// Serviço de tarefas

async function atualizar(id, dadosParciais) {
  await delay(300)

  const tasks = getAll()
  const index = tasks.findIndex((task) => task.id === id)

  if (index === -1) {
    throw new Error('Tarefa não encontrada.')
  }

  const atual = tasks[index]

  const vaiConcluir =
    dadosParciais.status === 'concluida' &&
    atual.status !== 'concluida'

  const vaiReabrir =
    dadosParciais.status === 'pendente' &&
    atual.status === 'concluida'

  const atualizada = {
    ...atual,
    ...dadosParciais,
    atualizadoEm: new Date().toISOString(),
    concluidoEm: vaiConcluir
      ? new Date().toISOString()
      : vaiReabrir
        ? null
        : atual.concluidoEm,
  }

  const proximas = [...tasks]
  proximas[index] = atualizada

  writeCollection(COLECAO, proximas)

  return atualizada
}

async function remover(id) {
  await delay(300)

  const tasks = getAll()

  writeCollection(
    COLECAO,
    tasks.filter((task) => task.id !== id),
  )
}

const taskService = {
  listarPorUsuario,
  criar,
  atualizar,
  remover,
}
