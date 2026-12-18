import { AlertTriangle, Calendar } from 'lucide-react' 
  
import { estaAtrasada, formatarPrazo } from '../utils/tasks' 
import { PriorityBadge } from './PriorityBadge' 
  
function TaskCard({ task }) { 
  const concluida = task.status === 'concluida' 
  const atrasada = estaAtrasada(task) 
  return ( 
    <div 
      className={`bg-surface border border-outline rounded-lg shadow-lg p-4 ${concluida ? 'opacity-60' : 
''}`} 
    > 
      <div className="flex items-center gap-4"> 
        <div className="flex-1 min-w-0 flex flex-col gap-2"> 
          <span 
            className={`text-md font-medium break-words ${concluida ? 'line-through text-on-surfacemuted' : 'text-on-surface'}`} 
          > 
            {task.titulo} 
          </span> 
          <div className="flex flex-wrap items-center gap-2"> 
            <PriorityBadge prioridade={task.prioridade} /> 
            {task.prazo ? ( 
              <span 
                className={`inline-flex items-center gap-1 text-xs ${atrasada ? 'text-danger fontssemibold' : 'text-on-surface-muted'}`} 
              > 
                {atrasada ? ( 
                  <AlertTriangle size={14} className="shrink-0" aria-hidden="true" /> 
                ) : ( 
                  <Calendar size={14} className="shrink-0" aria-hidden="true" /> 
                )} 
                {formatarPrazo(task.prazo)} 
              </span> 
            ) : null} 
          </div> 
        </div> 
      </div> 
    </div> 
   ) 
} 
  
export { TaskCard }