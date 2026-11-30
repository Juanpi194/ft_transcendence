import { Link } from "react-router"
import { useTranslation } from "react-i18next"
import styles from "./NotFoundPage.module.css"

// Se pinta cuando la dirección no coincide con ninguna ruta (path="*")
export function NotFoundPage() {
  const { t } = useTranslation()

  return (
    <section className={styles.notFound}>
      <h1 className={styles.title}>{t("notFound.title")}</h1>
      <Link to="/" className={styles.link}>{t("notFound.backHome")}</Link>
    </section>
  )
}
