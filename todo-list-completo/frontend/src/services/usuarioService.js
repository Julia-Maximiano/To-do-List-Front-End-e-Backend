import { esperar, gerarId, ler, salvar } from './mockStorage'

const CHAVE = 'usuarios'

const USUARIO_DEMO = {
  id: 'usuario-demo',
  nome: 'Usuário Demo',
  email: 'demo@todolist.com',
  senha: 'demo123',
}

function listar() {
  return ler(CHAVE, [USUARIO_DEMO])
}

async function criar(dados) {
  await esperar()

  const usuarios = listar()
  const emailExiste = usuarios.some(
    (usuario) => usuario.email.toLowerCase() === dados.email.toLowerCase(),
  )

  if (emailExiste) {
    throw new Error('Já existe uma conta com este e-mail.')
  }

  const novoUsuario = {
    id: gerarId(),
    nome: dados.nome.trim(),
    email: dados.email.trim().toLowerCase(),
    senha: dados.senha,
  }

  salvar(CHAVE, [...usuarios, novoUsuario])

  return novoUsuario
}

async function entrar(email, senha) {
  await esperar()

  const usuario = listar().find(
    (item) =>
      item.email.toLowerCase() === email.trim().toLowerCase() &&
      item.senha === senha,
  )

  if (!usuario) {
    throw new Error('E-mail ou senha incorretos.')
  }

  return {
    id: usuario.id,
    nome: usuario.nome,
    email: usuario.email,
  }
}

const usuarioService = {
  criar,
  entrar,
}

export { usuarioService }
