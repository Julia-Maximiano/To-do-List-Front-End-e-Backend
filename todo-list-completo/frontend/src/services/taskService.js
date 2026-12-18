import { delay, generateId, readCollection, writeCollection } from './mockStorage' 
  
 const COLECAO = 'tasks'
  
+async function criar(dados) { 
  await delay(400) 
  const agora = new Date().toISOString() 
  const novaTask = { 
    ...dados, 
   id: generateId('task'), 
    status: 'pendente', 
    criadoEm: agora, 
    atualizadoEm: agora, 
    concluidoEm: null, 
} 
  writeCollection(COLECAO, [novaTask, ...getAll()]) 
  return novaTask 
} 
 const taskService = { 
   listarPorUsuario, 
  criar, 
 }