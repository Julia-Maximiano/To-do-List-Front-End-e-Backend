import { useEffect, useState } from 'react' 
  
import { useAuth } from '../context/AuthContext' 
import { taskService } from '../services/taskService' 
  
function useTasks() { 
  const { usuario } = useAuth() 
  const [tasks, setTasks] = useState([]) 
  const [carregando, setCarregando] = useState(true) 
  const [erro, setErro] = useState(null) 
  const [tentativa, setTentativa] = useState(0) 
  useEffect(() => { 
    let cancelado = false 
    setCarregando(true) 
    setErro(null) 
    taskService 
      .listarPorUsuario(usuario.id) 
      .then((lista) => { 
        if (cancelado) return 
        setTasks(lista) 
      }) 
      .catch((e) => { 
        if (!cancelado) setErro(e) 
      }) 
      .finally(() => { 
        if (!cancelado) setCarregando(false) 
      }) 
    return () => { 
      cancelado = true 
    } 
  }, [usuario.id, tentativa]) 
  function recarregar() { 
    setTentativa((atual) => atual + 1) 
  } 
  return { tasks, carregando, erro, recarregar } 
} 
  
export { useTasks } 