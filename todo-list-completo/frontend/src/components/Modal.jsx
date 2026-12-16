import { useEffect, useId, useRef } from 'react'
import { createPortal } from 'react-dom'

function Modal({ open, onClose, title, children }) {
  const dialogRef = useRef(null)
  const closeRef = useRef(null)
  const tituloId = useId()
  const onCloseRef = useRef(onClose)

  useEffect(() => {
    onCloseRef.current = onClose
  }, [onClose])

  useEffect(() => {
    if (!open) {
      return undefined
    }

    const elementoAnterior = document.activeElement

    closeRef.current?.focus()

    function aoTeclar(evento) {
      if (evento.key === 'Escape') {
        onCloseRef.current()
      }

      if (evento.key === 'Tab') {
        const elementos = dialogRef.current?.querySelectorAll(
          'button, a[href], input, select, textarea, [tabindex]:not([tabindex="-1"])',
        )
        const primeiro = elementos?.[0]
        const ultimo = elementos?.[elementos.length - 1]

        if (evento.shiftKey && document.activeElement === primeiro) {
          evento.preventDefault()
          ultimo?.focus()
        } else if (!evento.shiftKey && document.activeElement === ultimo) {
          evento.preventDefault()
          primeiro?.focus()
        }
      }
    }

    document.addEventListener('keydown', aoTeclar)

    return () => {
      document.removeEventListener('keydown', aoTeclar)
      elementoAnterior?.focus()
    }
  }, [open])

  if (!open) {
    return null
  }

  return createPortal(
    <div className="modal-backdrop" onMouseDown={onClose}>
      <section
        ref={dialogRef}
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby={tituloId}
        onMouseDown={(evento) => evento.stopPropagation()}
      >
        <div className="modal-heading">
          <h2 id={tituloId}>{title}</h2>
          <button
            ref={closeRef}
            type="button"
            className="icon-button"
            onClick={onClose}
            aria-label="Fechar janela"
          >
            ×
          </button>
        </div>
        {children}
      </section>
    </div>,
    document.body,
  )
}

export { Modal }
