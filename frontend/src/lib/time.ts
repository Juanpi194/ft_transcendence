import i18n, { LOCALE } from "../i18n"

const MINUTE = 60_000
const HOUR = 60 * MINUTE
const DAY = 24 * HOUR

// Intl da el texto ya en español ("hace 5 min"), sin escribir a mano
// singulares/plurales. `numeric: "always"` evita "ayer" y fuerza "hace 1 d".
const relative = new Intl.RelativeTimeFormat(LOCALE, { style: "short", numeric: "always" })
const joinedDate = new Intl.DateTimeFormat(LOCALE, { month: "long", year: "numeric" })
const fullTime = new Intl.DateTimeFormat(LOCALE, { hour: "2-digit", minute: "2-digit" })
const fullDay = new Intl.DateTimeFormat(LOCALE, { day: "numeric", month: "short", year: "numeric" })

// "hace 5 min", "hace 2 h", "hace 3 d". `now` se puede pasar para que los
// tests no dependan del reloj real.
export function formatTimeAgo(iso: string, now: number = Date.now()): string {
  const diff = now - new Date(iso).getTime()

  // Menos de un minuto, o una fecha futura (diff negativo): lo tratamos como
  // "ahora" en vez de enseñar "hace -3 min".
  if (diff < MINUTE) return i18n.t("time.now")

  // Nos quedamos con la mayor unidad entera: 130 min se ve como "2 h".
  if (diff < HOUR) return relative.format(-Math.floor(diff / MINUTE), "minute")
  if (diff < DAY) return relative.format(-Math.floor(diff / HOUR), "hour")
  return relative.format(-Math.floor(diff / DAY), "day")
}

// "noviembre de 2026" (para "Se unió en ...").
export function formatJoinedDate(iso: string): string {
  return joinedDate.format(new Date(iso))
}

// "16:42 · 30 nov 2026" (fecha completa de la página de un tweet).
export function formatFullDate(iso: string): string {
  const date = new Date(iso)
  return `${fullTime.format(date)} · ${fullDay.format(date)}`
}
