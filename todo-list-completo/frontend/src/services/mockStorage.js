const PREFIXO = 'todolist:'

function ler(chave, valorInicial = []) {
  const conteudo = localStorage.getItem(`${PREFIXO}${chave}`)

  if (conteudo === null) {
    salvar(chave, valorInicial)
    return valorInicial
  }

  try {
    return JSON.parse(conteudo)
  } catch {
    return valorInicial
  }
}

function salvar(chave, dados) {
  localStorage.setItem(`${PREFIXO}${chave}`, JSON.stringify(dados))
}

function gerarId() {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`
}

function esperar(tempo = 200) {
  return new Promise((resolve) => setTimeout(resolve, tempo))
}

export { ler, salvar, gerarId, esperar }
