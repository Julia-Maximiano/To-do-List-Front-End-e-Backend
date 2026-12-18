import { delay, readCollection } from './mockStorage' 
  
const COLECAO = 'tasks' 
  
const tasksFixture = [ 
  { 
    id: 'task-1', 
    usuarioId: 'usuario-1', 
    titulo: 'Revisar proposta do cliente', 
    status: 'pendente', 
    prioridade: 'urgente', 
    prazo: '2026-01-05', 
    criadoEm: '2026-01-01T10:00:00.000Z', 
    atualizadoEm: '2026-01-01T10:00:00.000Z', 
    concluidoEm: null, 
  }, 
  { 
    id: 'task-2', 
    usuarioId: 'usuario-1', 
    titulo: 'Organizar planilha de gastos', 
    status: 'pendente', 
    prioridade: 'media', 
    prazo: '2026-01-20', 
    criadoEm: '2026-01-02T09:00:00.000Z', 
    atualizadoEm: '2026-01-02T09:00:00.000Z', 
    concluidoEm: null, 
  }, 
  { 
    id: 'task-3', 
    usuarioId: 'usuario-1', 
    titulo: 'Comprar presente de aniversário', 
    status: 'pendente', 
    prioridade: 'baixa', 
    prazo: null, 
    criadoEm: '2026-01-03T14:00:00.000Z', 
    atualizadoEm: '2026-01-03T14:00:00.000Z', 
    concluidoEm: null, 
  }, 
  { 
    id: 'task-4', 
    usuarioId: 'usuario-1', 
    titulo: 'Enviar relatório mensal', 
    status: 'concluida', 
    prioridade: 'alta', 
    prazo: '2026-01-04', 
    criadoEm: '2025-12-28T08:00:00.000Z', 
    atualizadoEm: '2026-01-03T11:00:00.000Z', 
    concluidoEm: '2026-01-03T11:00:00.000Z', 
  }, 
]
function getAll() { 
  return readCollection(COLECAO, tasksFixture) 
} 
  
async function listarPorUsuario(usuarioId) { 
  await delay(300) 
  return getAll().filter((task) => task.usuarioId === usuarioId) 
} 
  
const taskService = { 
  listarPorUsuario, 
} 
  
export { taskService }