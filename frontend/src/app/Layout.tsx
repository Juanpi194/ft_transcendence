import { useState } from "react"
import { Outlet } from "react-router"
import { useTranslation } from "react-i18next"
import { ComingSoon } from "../components/ComingSoon"
import { Modal } from "../components/Modal"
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

      {/* Con Esc el <dialog> se cierra solo y Modal avisa con onClose, por eso
          onClose tiene que dejar siempre `open` en false. */}
      <Modal open={composeOpen} onClose={() => setComposeOpen(false)} title={t("nav.compose")}>
        {/* El formulario para escribir el tweet llega más adelante */}
        <ComingSoon section={t("nav.compose")} />
      </Modal>
    </SessionTweetsProvider>
  )
}
