import { Search } from 'lucide-react' 
  
import { Select } from './Select' 
  
function TaskFilters({ filtros, onChangeFiltros }) { 
  return ( 
    <div className="flex flex-col gap-3"> 
      <div className="relative"> 
        <Search 
          size={16} 
          aria-hidden="true" 
          className="absolute left-3.5 top-1/2 -translate-y-1/2 text-on-surface-muted pointer-events
none" 
        /> 
        <input 
          type="text" 
          placeholder="Pesquisar tarefas (mínimo 3 letras)..." 
          aria-label="Pesquisar tarefas" 
          value={filtros.busca} 
          onChange={(evento) => onChangeFiltros({ busca: evento.target.value })} 
          className="w-full bg-surface border border-outline text-on-surface rounded-md py-3 pl-10 pr-4 
text-base placeholder:text-on-surface-muted focus:outline-none focus:border-transparent 
focus:ring-2 focus:ring-primary" 
        /> 
      </div> 
      <div className="grid grid-cols-1 gap-3 md:grid-cols-3"> 
        <Select 
          value={filtros.status} 
          onChange={(evento) => onChangeFiltros({ status: evento.target.value })} 
          aria-label="Filtrar por status" 
        > 
          <option value="todas">Todos os status</option> 
          <option value="pendente">Pendentes</option> 
          <option value="concluida">Concluídas</option> 
        </Select> 
        <Select 
          value={filtros.prioridade} 
          onChange={(evento) => onChangeFiltros({ prioridade: evento.target.value })} 
          aria-label="Filtrar por prioridade" 
        > 
          <option value="todas">Todas as prioridades</option> 
          <option value="urgente">Urgente</option> 
          <option value="alta">Alta</option> 
          <option value="media">Média</option> 
          <option value="baixa">Baixa</option> 
        </Select> 
        <Select 
          value={filtros.ordenarPor} 
          onChange={(evento) => onChangeFiltros({ ordenarPor: evento.target.value })} 
          aria-label="Ordenar por" 
        > 
          <option value="recente">Mais recentes</option> 
          <option value="prazo">Prazo mais próximo</option> 
          <option value="prioridade">Prioridade</option> 
        </Select> 
      </div> 
    </div> 
  ) 
} 
  
export { TaskFilters }