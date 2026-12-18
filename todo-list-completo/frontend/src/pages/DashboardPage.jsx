import { AlertTriangle, Calendar, CheckCircle2, ClipboardList, Clock, PartyPopper } from 'lucide-react' 
import { Link, useNavigate } from 'react-router-dom' 
  
import { Card } from '../components/Card' 
import { EmptyState } from '../components/EmptyState' 
import { PriorityBadge } from '../components/PriorityBadge' 
import { StatCard } from '../components/StatCard' 
import { useAuth } from '../context/AuthContext' 
import { useTasks } from '../hooks/useTasks' 
import { estaAtrasada, formatarPrazo } from '../utils/tasks' 
  
const MAX_PROXIMAS = 5 
  
function selecionarProximas(tasks) { 
  return tasks 
    .filter((task) => task.status === 'pendente') 
    .sort((a, b) => { 
      if (!a.prazo) return 1 
      if (!b.prazo) return -1 
      return new Date(a.prazo) - new Date(b.prazo) 
    }) 
    .slice(0, MAX_PROXIMAS) 
} 
  
function DashboardPage() { 
  const { usuario } = useAuth() 
  const navigate = useNavigate() 
  const { tasks, carregando, erro, recarregar } = useTasks() 
  const primeiroNome = usuario?.nome?.split(' ')[0] ?? '' 
  const concluidas = tasks.filter((task) => task.status === 'concluida').length 
  const pendentes = tasks.length - concluidas 
  const atrasadas = tasks.filter(estaAtrasada).length 
  const proximas = selecionarProximas(tasks) 
  let conteudo 
  if (carregando) { 
    conteudo = <p className="text-center text-on-surface-muted p-6">Carregando seu painel...</p> 
  } else if (erro) { 
    conteudo = ( 
      <div role="alert"> 
        <EmptyState 
          icon={AlertTriangle} 
          title="Algo deu errado" 
          description="Não foi possível carregar os dados." 
          actionLabel="Tentar novamente" 
          onAction={recarregar} 
        /> 
      </div> 
    ) 
  } else { 
    conteudo = ( 
      <> 
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4"> 
          <StatCard icon={ClipboardList} label="Total" value={tasks.length} /> 
          <StatCard icon={Clock} label="Pendentes" value={pendentes} tone="primary" /> 
          <StatCard icon={CheckCircle2} label="Concluídas" value={concluidas} tone="success" /> 
          <StatCard icon={AlertTriangle} label="Atrasadas" value={atrasadas} tone="danger" /> 
        </div> 
        <Card className="flex flex-col gap-4"> 
          <div className="flex items-center justify-between gap-4"> 
            <h2 className="font-display font-semibold text-md">Próximas tarefas</h2> 
            <Link to="/tasks" className="text-primary text-sm font-medium hover:underline"> 
             Ver todas → 
            </Link> 
          </div> 
          {proximas.length > 0 ? ( 
            <ul className="flex flex-col gap-3"> 
              {proximas.map((task) => ( 
                <li key={task.id} className="flex items-center gap-3 p-3 bg-surface rounded-md"> 
                  <PriorityBadge prioridade={task.prioridade} /> 
                  <span className="flex-1 min-w-0 truncate">{task.titulo}</span> 
                  {task.prazo ? ( 
                    <span 
                      className={`inline-flex items-center gap-1 text-sm whitespace-nowrap 
${estaAtrasada(task) ? 'text-danger font-medium' : 'text-on-surface-muted'}`} 
                    > 
                      {estaAtrasada(task) ? ( 
                        <AlertTriangle size={14} className="shrink-0" aria-hidden="true" /> 
                      ) : ( 
                        <Calendar size={14} className="shrink-0" aria-hidden="true" /> 
                      )} 
                      {formatarPrazo(task.prazo)} 
                    </span> 
                  ) : null} 
                </li> 
              ))} 
            </ul> 
          ) : tasks.length === 0 ? ( 
            <EmptyState 
              icon={ClipboardList} 
              title="Você ainda não tem tarefas" 
              description="Crie a primeira para começar a organizar seu dia." 
              actionLabel="Criar tarefa" 
              onAction={() => navigate('/tasks')} 
              titleAs="h3" 
            /> 
          ) : ( 
            <EmptyState 
              icon={PartyPopper} 
              title="Tudo em dia!" 
              description="Nenhuma tarefa pendente no momento." 
              titleAs="h3" 
            /> 
          )} 
        </Card> 
      </> 
    ) 
  } 
  return ( 
    <div className="w-full max-w-narrow mx-auto px-4 py-8 flex flex-col gap-6"> 
      <div className="flex flex-col gap-2"> 
        <h1 className="font-display font-bold text-xl">Olá, {primeiroNome}!</h1> 
        <p className="text-on-surface-muted">Aqui está um resumo das suas tarefas.</p> 
      </div> 
      {conteudo} 
    </div> 
  ) 
} 
  
export { DashboardPage }