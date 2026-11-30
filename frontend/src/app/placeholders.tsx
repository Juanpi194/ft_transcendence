import { useSearchParams } from "react-router"
import { useTranslation } from "react-i18next"
import { ComingSoonPage } from "./ComingSoonPage"

// Marcador provisional: se sustituirá por la página de Buscar de verdad.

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
