import { useEffect, useId, useRef, type MouseEvent, type ReactNode } from "react"
import { useTranslation } from "react-i18next"
import { Button } from "./Button"
import styles from "./Modal.module.css"

type ModalProps = {
  open: boolean
  onClose: () => void
  title: string
  children: ReactNode
}

// Usa el <dialog> nativo: el navegador ya se encarga de dejar el resto de la
// página inactiva, atrapar el foco dentro y cerrar con Esc.
export function Modal({ open, onClose, title, children }: ModalProps) {
  const { t } = useTranslation()
  const dialogRef = useRef<HTMLDialogElement>(null)
  const titleId = useId()

  // `open` es un estado de React, pero abrir y cerrar un <dialog> se hace
  // llamando a sus métodos: este efecto mantiene los dos sincronizados.
  useEffect(() => {
    const dialog = dialogRef.current
    if (!dialog) return
    if (open && !dialog.open) dialog.showModal()
    if (!open && dialog.open) dialog.close()
  }, [open])

  // El navegador avisa con el evento "close" cuando el diálogo se cierra, sea
  // por Esc o por nuestro dialog.close(). Solo avisamos hacia fuera si `open`
  // sigue en true (o sea, ha sido el usuario con Esc): si el padre ya lo ha
  // cerrado él mismo, llamar otra vez a onClose sería un aviso repetido.
  function handleClose() {
    if (open) onClose()
  }

  // El fondo oscuro (::backdrop) no es un elemento aparte: un clic sobre él
  // llega al propio <dialog>. Un clic dentro del contenido tiene como destino
  // un elemento hijo, por eso se compara el destino con el <dialog>.
  function handleClick(event: MouseEvent<HTMLDialogElement>) {
    if (event.target === event.currentTarget) onClose()
  }

  return (
    <dialog
      ref={dialogRef}
      className={styles.dialog}
      aria-labelledby={titleId}
      onClose={handleClose}
      onClick={handleClick}
    >
      {/* El padding va en este div y no en el <dialog>: así un clic en el
          margen del contenido no se confunde con un clic en el fondo. */}
      <div className={styles.content}>
        <header className={styles.header}>
          <h2 id={titleId} className={styles.title}>{title}</h2>
          <Button variant="ghost" aria-label={t("common.close")} onClick={onClose}>×</Button>
        </header>
        {children}
      </div>
    </dialog>
  )
}
