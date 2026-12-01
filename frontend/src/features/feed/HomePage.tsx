import { useSearchParams } from "react-router"
import { useTranslation } from "react-i18next"
import { Tabs } from "../../components/Tabs"
import { Composer } from "../tweets/Composer"
import { ForYouMap } from "./forYouMap/ForYouMap"
import { FollowingList } from "./FollowingList"
import styles from "./HomePage.module.css"

type HomeTab = "forYou" | "following"

export function HomePage() {
  const { t } = useTranslation()
  // La pestaña activa vive en la URL (/?tab=siguiendo) y no en un useState:
  // así, al abrir un tweet desde «Siguiendo» y volver atrás, el navegador
  // vuelve a esa dirección y se encuentra la misma pestaña. Con un useState
  // se perdería al desmontarse la página y siempre caería en «Para ti».
  const [searchParams, setSearchParams] = useSearchParams()
  // Sin parámetro, o con un valor que no conocemos, se enseña «Para ti».
  const tab: HomeTab = searchParams.get("tab") === "siguiendo" ? "following" : "forYou"

  function changeTab(next: HomeTab) {
    // replace: la pestaña sustituye la entrada actual del historial en vez de
    // añadir otra, así «atrás» no obliga a pasar por cada pestaña que miraste.
    setSearchParams(next === "following" ? { tab: "siguiendo" } : {}, { replace: true })
  }

  const tabs: { id: HomeTab; label: string }[] = [
    { id: "forYou", label: t("home.forYou") },
    { id: "following", label: t("home.following") },
  ]

  return (
    <>
      <header className={styles.header}>
        <h1 className={styles.title}>{t("nav.home")}</h1>
      </header>

      <Tabs tabs={tabs} active={tab} onChange={changeTab} />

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
          <ForYouMap />
        )}
      </div>
    </>
  )
}
