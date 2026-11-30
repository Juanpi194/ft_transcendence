import { useParams, useSearchParams } from "react-router"
import { useTranslation } from "react-i18next"
import { EmptyState } from "../components/EmptyState"
import { ComingSoonPage } from "./ComingSoonPage"

// Marcadores provisionales: cada uno se sustituye por la página de verdad en
// las tareas 7 a 11 (Inicio, Tweet, Perfil y Buscar), así que son lo mínimo.

export function HomePlaceholder() {
  const { t } = useTranslation()
  return <EmptyState><h1>{t("nav.home")}</h1></EmptyState>
}

export function ProfilePlaceholder() {
  const { username } = useParams()
  return <EmptyState><h1>@{username}</h1></EmptyState>
}

export function TweetPlaceholder() {
  const { id } = useParams()
  return <EmptyState><h1>{id}</h1></EmptyState>
}

export function SearchPlaceholder() {
  const { t } = useTranslation()
  const [searchParams] = useSearchParams()
  const q = searchParams.get("q")

  return (
    <ComingSoonPage sectionKey="nav.search">
      {/* Sin ?q= (por ejemplo, desde el 🔎 del menú) no hay nada que repetir */}
      {q && <p>{t("search.youSearched", { q })}</p>}
    </ComingSoonPage>
  )
}
