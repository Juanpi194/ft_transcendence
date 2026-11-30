import i18n from "i18next"
import { initReactI18next } from "react-i18next"
import es from "./es.json"

// Idioma único por ahora. Se exporta aparte para que el formateo de fechas
// y números (Intl) use el mismo idioma que los textos.
export const LOCALE = "es"

// Se inicializa al importar este archivo (main.tsx lo importa antes que el router),
// así los componentes pueden usar useTranslation() sin configurar nada más.
i18n.use(initReactI18next).init({
  lng: LOCALE,
  resources: { es: { translation: es } },
  // React ya escapa el texto al pintarlo; si i18next también lo hiciera,
  // las comillas y los & saldrían escapados (&quot;, &amp;).
  interpolation: { escapeValue: false },
})

export default i18n
