import { Link, NavLink } from "react-router"
import { useTranslation } from "react-i18next"
import { Avatar } from "../components/Avatar"
import { CURRENT_USERNAME, getCurrentUser } from "../mocks"
import styles from "./Sidebar.module.css"

type SidebarProps = {
  // Abre el modal de publicar; el modal vive en Layout
  onCompose: () => void
}

// NavLink avisa de si su enlace es el de la página actual (isActive) para que
// el CSS pueda resaltarlo. La clase `active` de NavLink no sirve aquí: los CSS
// Modules cambian los nombres de las clases, así que se añade la nuestra.
function linkClass({ isActive }: { isActive: boolean }) {
  return isActive ? `${styles.link} ${styles.active}` : styles.link
}

// Igual que el anterior, más la clase que lo oculta con la ventana ancha
function searchLinkClass(state: { isActive: boolean }) {
  return `${linkClass(state)} ${styles.searchLink}`
}

export function Sidebar({ onCompose }: SidebarProps) {
  const { t } = useTranslation()
  const me = getCurrentUser()

  return (
    <nav className={styles.sidebar} aria-label={t("nav.mainMenu")}>
      {/* La columna (.sidebar) siempre ocupa el mismo ancho. El panel va en
          posición absoluta dentro de ella, así que al ensancharse tapa el
          centro en vez de empujarlo. */}
      <div className={styles.panel}>
        {/* Link y no NavLink: "/" coincide con todas las rutas y estaría siempre resaltado.
            aria-label porque el texto visible («42») no dice a dónde lleva el enlace. */}
        <Link to="/" className={styles.logo} aria-label={t("nav.home")}>42</Link>

        {/* Cada enlace es: el icono (un emoji) en una caja de ancho fijo, para que
            no se mueva al desplegar el menú, y el nombre al lado. El nombre se
            oculta con el menú plegado, pero el lector de pantalla siempre lo
            lee gracias al aria-label. */}
        <NavLink to="/" end className={linkClass} aria-label={t("nav.home")}>
          <span className={styles.icon} aria-hidden="true">🏠</span>
          <span className={styles.label}>{t("nav.home")}</span>
        </NavLink>

        {/* Solo se ve con la ventana estrecha, cuando la columna derecha (con su
            buscador) desaparece. */}
        <NavLink to="/buscar" className={searchLinkClass} aria-label={t("nav.search")}>
          <span className={styles.icon} aria-hidden="true">🔎</span>
          <span className={styles.label}>{t("nav.search")}</span>
        </NavLink>

        <NavLink to="/chat" className={linkClass} aria-label={t("nav.chat")}>
          <span className={styles.icon} aria-hidden="true">💬</span>
          <span className={styles.label}>{t("nav.chat")}</span>
        </NavLink>

        <NavLink to="/lienzo" className={linkClass} aria-label={t("nav.canvas")}>
          <span className={styles.icon} aria-hidden="true">🎨</span>
          <span className={styles.label}>{t("nav.canvas")}</span>
        </NavLink>

        <NavLink to={`/u/${CURRENT_USERNAME}`} className={linkClass} aria-label={t("nav.profile")}>
          <span className={styles.icon} aria-hidden="true">👤</span>
          <span className={styles.label}>{t("nav.profile")}</span>
        </NavLink>

        <NavLink to="/ajustes" className={linkClass} aria-label={t("nav.settings")}>
          <span className={styles.icon} aria-hidden="true">⚙️</span>
          <span className={styles.label}>{t("nav.settings")}</span>
        </NavLink>

        <button type="button" className={styles.compose} aria-label={t("nav.compose")} onClick={onCompose}>
          ＋
        </button>

        {/* Link y no NavLink: ya hay un enlace a tu perfil arriba, y con NavLink
            los dos se resaltarían a la vez. */}
        <Link to={`/u/${me.username}`} className={`${styles.link} ${styles.me}`} aria-label={t("nav.myProfile")}>
          <span className={styles.icon}><Avatar user={me} size="sm" /></span>
          <span className={styles.label}>@{me.username}</span>
        </Link>
      </div>
    </nav>
  )
}
