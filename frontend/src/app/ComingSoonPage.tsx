import type { ReactNode } from "react"
import { useTranslation } from "react-i18next"
import { ComingSoon } from "../components/ComingSoon"

type ComingSoonPageProps = {
  // Clave del nombre de la sección en es.json (por ejemplo "nav.chat"). Se
  // recibe la clave y no el texto para poder escribirla directamente en la
  // tabla de rutas, donde todavía no se puede usar t().
  sectionKey: string
  children?: ReactNode
}

// Página de una sección que todavía no existe (Chat, Lienzo, Ajustes, Buscar).
export function ComingSoonPage({ sectionKey, children }: ComingSoonPageProps) {
  const { t } = useTranslation()
  return <ComingSoon section={t(sectionKey)}>{children}</ComingSoon>
}
