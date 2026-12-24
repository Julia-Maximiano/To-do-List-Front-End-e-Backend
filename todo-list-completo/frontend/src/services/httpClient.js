import { lerToken } from '../context/authStorage' 
  
const URL_DA_API = import.meta.env.VITE_API_URL 
  
let aoSessaoInvalida = () => {} 
  
function registrarAoSessaoInvalida(funcao) { 
  aoSessaoInvalida = funcao 
} 
  
class ErroHttp extends Error { 
  constructor(status, mensagem) { 
    super(mensagem) 
    this.name = 'ErroHttp' 
    this.status = status 
  } 
} 
  
function montarUrl(caminho, consulta) { 
  const url = new URL(caminho, URL_DA_API) 
  for (const [chave, valor] of Object.entries(consulta ?? {})) { 
    if (valor !== undefined && valor !== null && valor !== '') { 
      url.searchParams.set(chave, valor) 
    } 
  } 
  return url 
} 
  
async function requisicao(caminho, { metodo = 'GET', corpo, consulta } = {}) { 
  if (!URL_DA_API) { 
    throw new Error
  } 
  const cabecalhos = {} 
  if (corpo !== undefined) { 
    cabecalhos['Content-Type'] = 'application/json' 
  } 
  const token = lerToken() 
  if (token) { 
    cabecalhos.Authorization = `Bearer ${token}` 
  } 
  let resposta 
  try { 
    resposta = await fetch(montarUrl(caminho, consulta), { 
      method: metodo, 
      headers: cabecalhos, 
      body: corpo !== undefined ? JSON.stringify(corpo) : undefined, 
    }) 
  } catch { 
    throw new Error('Não foi possível falar com o servidor. Verifique se a API está no ar.') 
  } 
  if (resposta.status === 204) { 
    return null 
  } 
  const dados = await resposta.json().catch(() => null) 
  if (!resposta.ok) { 
    if (resposta.status === 401 && token) { 
      aoSessaoInvalida() 
    } 
    throw new ErroHttp(resposta.status, dados?.detail ?? `Erro ${resposta.status} ao falar com o 
servidor.`)
} 
  return dados 
} 
  
export { requisicao, registrarAoSessaoInvalida, ErroHttp }