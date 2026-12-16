import { Modal } from './Modal'

function TermosDeUsoModal({ open, onClose }) {
  return (
    <Modal open={open} onClose={onClose} title="Termos de uso">
      <div className="terms-content">
        <h3>Uso da aplicação</h3>
        <p>O ToDo List é um projeto educacional para organizar tarefas pessoais.</p>
        <h3>Armazenamento</h3>
        <p>Esta versão didática guarda os dados no armazenamento local do navegador.</p>
        <h3>Responsabilidade</h3>
        <p>Não utilize dados pessoais ou senhas reais nesta versão de demonstração.</p>
      </div>
    </Modal>
  )
}

export { TermosDeUsoModal }
