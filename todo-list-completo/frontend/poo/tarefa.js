class Tarefa { 
  #titulo 
  #prioridade 
  #status 
  constructor(titulo, prioridade = 'media') { 
    this.#titulo = titulo.trim() 
    this.#prioridade = prioridade 
    this.#status = 'pendente' 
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
  get estaConcluida() { 
    return this.#status === 'concluida' 
  } 
  toJSON() { 
    return { titulo: this.#titulo, prioridade: this.#prioridade, status: this.#status } 
  } 
} 
  
const estudar = new Tarefa('  Estudar React  ', 'alta') 
const pao = new Tarefa('Comprar pão') 
  
console.log(estudar.titulo) // 'Estudar React' (o construtor tirou os espaços) 
console.log(pao.prioridade) // 'media' (o valor padrão) 
console.log(estudar.estaConcluida) // false 
  
try { 
  estudar.titulo = 'Outro título' 
} catch (e) { 
  console.log('Não deu para trocar:', e.message) 
} 
  
console.log(JSON.stringify([estudar, pao]))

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
