import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { useAuth } from '../context/AuthContext'
import { Button } from './Button'
import { Card } from './Card'
import { Input } from './Input'
import { TermosDeUsoModal } from './TermosDeUsoModal'

function CadastroForm() {
  const [nome, setNome] = useState('')
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [confirmarSenha, setConfirmarSenha] = useState('')
  const [aceite, setAceite] = useState(false)
  const [termosAbertos, setTermosAbertos] = useState(false)
  const [erro, setErro] = useState('')
  const [carregando, setCarregando] = useState(false)
  const { cadastrar } = useAuth()
  const navegar = useNavigate()

  async function aoSubmeter(evento) {
    evento.preventDefault()
    setErro('')

    if (senha.length < 6) {
      setErro('A senha precisa ter pelo menos 6 caracteres.')
      return
    }

    if (senha !== confirmarSenha) {
      setErro('As senhas não conferem.')
      return
    }

    if (!aceite) {
      setErro('Você precisa aceitar os termos de uso.')
      return
    }

    setCarregando(true)

    try {
      await cadastrar({ nome, email, senha })
      navegar('/dashboard')
    } catch (erroCadastro) {
      setErro(erroCadastro.message)
    } finally {
      setCarregando(false)
    }
  }

  return (
    <>
      <Card className="form-card">
        <p className="eyebrow">É rápido e gratuito</p>
        <h1>Crie sua conta</h1>
        <p className="muted">Comece a organizar suas tarefas hoje.</p>

        <form onSubmit={aoSubmeter} className="form">
          <Input label="Nome" id="nome" value={nome} onChange={(e) => setNome(e.target.value)} autoComplete="name" placeholder="Seu nome" />
          <Input label="E-mail" id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" placeholder="voce@exemplo.com" />
          <Input label="Senha" id="senha" type="password" value={senha} onChange={(e) => setSenha(e.target.value)} autoComplete="new-password" placeholder="Pelo menos 6 caracteres" />
          <Input label="Confirme a senha" id="confirmarSenha" type="password" value={confirmarSenha} onChange={(e) => setConfirmarSenha(e.target.value)} autoComplete="new-password" placeholder="Digite a senha novamente" />

          <label className="check-line">
            <input type="checkbox" checked={aceite} onChange={(e) => setAceite(e.target.checked)} />
            <span>Li e aceito os <button type="button" className="text-button" onClick={() => setTermosAbertos(true)}>termos de uso</button>.</span>
          </label>

          {erro && <p className="message error" role="alert">{erro}</p>}
          <Button type="submit" disabled={carregando}>{carregando ? 'Criando conta...' : 'Criar conta'}</Button>
        </form>

        <p className="form-bottom">Já tem uma conta? <Link to="/login">Entrar</Link></p>
      </Card>

      <TermosDeUsoModal open={termosAbertos} onClose={() => setTermosAbertos(false)} />
    </>
  )
}

export { CadastroForm }
