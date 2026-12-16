import { createContext, useContext, useEffect, useState } from 'react'

import { obterSessao, salvarSessao, limparSessao } from '../services/authStorage'
import { usuarioService } from '../services/usuarioService'

const AuthContext = createContext(null)

function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null)
  const [carregando, setCarregando] = useState(true)

  useEffect(() => {
    setUsuario(obterSessao())
    setCarregando(false)
  }, [])

  async function login(email, senha) {
    const usuarioAutenticado = await usuarioService.entrar(email, senha)

    salvarSessao(usuarioAutenticado)
    setUsuario(usuarioAutenticado)

    return usuarioAutenticado
  }

  async function cadastrar(dados) {
    const novoUsuario = await usuarioService.criar(dados)
    const usuarioAutenticado = {
      id: novoUsuario.id,
      nome: novoUsuario.nome,
      email: novoUsuario.email,
    }

    salvarSessao(usuarioAutenticado)
    setUsuario(usuarioAutenticado)

    return usuarioAutenticado
  }

  function logout() {
    limparSessao()
    setUsuario(null)
  }

  return (
    <AuthContext.Provider
      value={{
        usuario,
        carregando,
        login,
        cadastrar,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

function useAuth() {
  const contexto = useContext(AuthContext)

  if (!contexto) {
    throw new Error('useAuth precisa ser usado dentro de AuthProvider.')
  }

  return contexto
}

export { AuthProvider, useAuth }
