const CHAVE_SESSAO = 'todolist:sessao'

function obterSessao() {
  const sessao = localStorage.getItem(CHAVE_SESSAO)

  if (!sessao) {
    return null
  }

  try {
    return JSON.parse(sessao)
  } catch {
    localStorage.removeItem(CHAVE_SESSAO)
    return null
  }
}

function salvarSessao(usuario) {
  localStorage.setItem(CHAVE_SESSAO, JSON.stringify(usuario))
}

function limparSessao() {
  localStorage.removeItem(CHAVE_SESSAO)
}

export { obterSessao, salvarSessao, limparSessao }
