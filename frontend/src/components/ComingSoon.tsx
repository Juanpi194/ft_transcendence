import type { ReactNode } from "react"
import { useTranslation } from "react-i18next"
import styles from "./ComingSoon.module.css"

type ComingSoonProps = {
  // Nombre de la sección ya traducido (por ejemplo t("nav.chat"))
  section: string
  children?: ReactNode
}

export function ComingSoon({ section, children }: ComingSoonProps) {
  const { t } = useTranslation()

  return (
    <section className={styles.comingSoon}>
      <h2 className={styles.title}>{t("comingSoon.title")}</h2>
      <p className={styles.body}>{t("comingSoon.body", { section })}</p>
      {children}
    </section>
  )
}
