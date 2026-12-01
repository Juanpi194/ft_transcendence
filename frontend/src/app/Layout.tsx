import { useState } from "react"
import { Outlet, ScrollRestoration } from "react-router"
import { useTranslation } from "react-i18next"
import { Modal } from "../components/Modal"
import { Composer } from "../features/tweets/Composer"
import { RightColumn } from "../layout/RightColumn"
import { Sidebar } from "../layout/Sidebar"
import { SessionTweetsProvider } from "./SessionTweetsProvider"
import styles from "./Layout.module.css"

// Lo que no cambia al navegar: el menú a la izquierda y la columna derecha.
// Solo cambia el centro (<Outlet />), que pinta la página de la ruta actual.
export function Layout() {
  const { t } = useTranslation()
  const [composeOpen, setComposeOpen] = useState(false)

  return (
    <SessionTweetsProvider>
      <div className={styles.layout}>
        <Sidebar onCompose={() => setComposeOpen(true)} />
        <main className={styles.main}>
          <Outlet />
        </main>
        <RightColumn />
      </div>

      {/* Una sola vez, aquí: al navegar a otra página vuelve arriba (si no, el
          scroll de la anterior se arrastra y no se ve el título) y al volver
          atrás recupera la posición que tenía. En una SPA el navegador no lo
          resuelve bien solo, porque la página no se recarga. */}
      <ScrollRestoration />

      {/* Con Esc el <dialog> se cierra solo y Modal avisa con onClose, por eso
          onClose tiene que dejar siempre `open` en false. */}
      <Modal open={composeOpen} onClose={() => setComposeOpen(false)} title={t("nav.compose")}>
        {/* Al publicar se cierra el modal; el tweet ya está en los de la sesión */}
        <Composer autoFocus onPublished={() => setComposeOpen(false)} />
      </Modal>
    </SessionTweetsProvider>
  )
}
