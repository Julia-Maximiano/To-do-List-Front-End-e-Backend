import { requisicao } from './httpClient' 
  
const LIMITE = 200 
  
async function listar(filtros = {}) { 
  return requisicao('/tasks', { consulta: { ...filtros, limit: LIMITE } }) 
} 
  
async function criar(dados) { 
  return requisicao('/tasks', { metodo: 'POST', corpo: dados }) 
} 
  
async function atualizar(id, dadosParciais) { 
  return requisicao(`/tasks/${id}`, { metodo: 'PATCH', corpo: dadosParciais }) 
} 
  
async function remover(id) { 
  await requisicao(`/tasks/${id}`, { metodo: 'DELETE' }) 
} 
  
const taskService = { 
  listar, 
  criar, 
  atualizar, 
  remover, 
} 
  
export { taskService } 