import { useState } from "react"
import { useTranslation } from "react-i18next"
import { EmptyState } from "../../components/EmptyState"
import { Tabs } from "../../components/Tabs"
import { Composer } from "../tweets/Composer"
import { FollowingList } from "./FollowingList"
import styles from "./HomePage.module.css"

type HomeTab = "forYou" | "following"

export function HomePage() {
  const { t } = useTranslation()
  // Pestaña activa: estado local, no hace falta que lo sepa nadie más
  const [tab, setTab] = useState<HomeTab>("forYou")

  const tabs: { id: HomeTab; label: string }[] = [
    { id: "forYou", label: t("home.forYou") },
    { id: "following", label: t("home.following") },
  ]

  return (
    <>
      <header className={styles.header}>
        <h1 className={styles.title}>{t("nav.home")}</h1>
      </header>

      <Tabs tabs={tabs} active={tab} onChange={setTab} />

      {/* Solo se pinta el panel de la pestaña activa. aria-label con el nombre de
          la pestaña para que el lector de pantalla diga en cuál está. */}
      <div role="tabpanel" aria-label={tabs.find((x) => x.id === tab)?.label}>
        {tab === "following" ? (
          <>
            <div className={styles.composer}>
              <Composer />
            </div>
            <FollowingList />
          </>
        ) : (
          // Provisional: la pestaña «Para ti» (el mapa) llega en la tarea 9
          <EmptyState>{t("comingSoon.title")}</EmptyState>
        )}
      </div>
    </>
  )
}
