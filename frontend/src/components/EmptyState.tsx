import type { ReactNode } from "react"
import styles from "./EmptyState.module.css"

type EmptyStateProps = {
  children: ReactNode
}

// Mensaje para cuando una lista no tiene nada que mostrar. Se usa un <div> y
// no un <p> porque el contenido puede llevar dentro otros elementos (enlaces, botones...).
export function EmptyState({ children }: EmptyStateProps) {
  return <div className={styles.empty}>{children}</div>
}
