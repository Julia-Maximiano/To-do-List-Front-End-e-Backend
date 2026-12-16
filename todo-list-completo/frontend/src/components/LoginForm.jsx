import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'
import { Button } from './Button'
import { Card } from './Card'
import { Input } from './Input'

function LoginForm() {
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)
  const { login } = useAuth()
  const navegar = useNavigate()

  async function aoSubmeter(evento) {
    evento.preventDefault()
    setErro('')
    setCarregando(true)

    try {
      await login(email, senha)
      navegar('/dashboard')
    } catch (erroLogin) {
      setErro(erroLogin.message)
    } finally {
      setCarregando(false)
    }
  }

  return (
    <Card className="form-card">
      <p className="eyebrow">Bem-vinda de volta</p>
      <h1>Entre na sua conta</h1>
      <p className="muted">Acesse suas tarefas e continue de onde parou.</p>

      <form onSubmit={aoSubmeter} className="form">
        <Input label="E-mail" id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" placeholder="voce@exemplo.com" />
        <Input label="Senha" id="senha" type="password" value={senha} onChange={(e) => setSenha(e.target.value)} autoComplete="current-password" placeholder="Sua senha" />
        {erro && <p className="message error" role="alert">{erro}</p>}
        <Button type="submit" disabled={carregando}>{carregando ? 'Entrando...' : 'Entrar'}</Button>
      </form>

      <div className="demo-box">
        <strong>Conta de demonstração</strong>
        <span>demo@todolist.com</span>
        <span>Senha: demo123</span>
      </div>

      <p className="form-bottom">Ainda não tem conta? <Link to="/cadastro">Criar conta</Link></p>
    </Card>
  )
}

export { LoginForm }
