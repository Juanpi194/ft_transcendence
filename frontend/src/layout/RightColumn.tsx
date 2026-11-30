import { useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router"
import { useTranslation } from "react-i18next"
import { Avatar } from "../components/Avatar"
import { Button } from "../components/Button"
import { getWhoToFollow } from "../mocks"
import type { User } from "../types"
import styles from "./RightColumn.module.css"

// Cada sugerencia guarda su propio "¿lo sigo?". Todavía no hay backend: al
// recargar la página se olvida.
function SuggestedUser({ user }: { user: User }) {
  const { t } = useTranslation()
  const [following, setFollowing] = useState(false)

  return (
    <li className={styles.suggestion}>
      <Avatar user={user} size="md" />
      <div className={styles.suggestionText}>
        <span className={styles.displayName}>{user.displayName}</span>
        <Link to={`/u/${user.username}`} className={styles.username}>@{user.username}</Link>
      </div>
      <Button variant={following ? "outline" : "primary"} onClick={() => setFollowing(!following)}>
        {following ? t("profile.following") : t("profile.follow")}
      </Button>
    </li>
  )
}

export function RightColumn() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [query, setQuery] = useState("")

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    // Sin esto el navegador recargaría la página al enviar el formulario
    event.preventDefault()
    const text = query.trim()
    // Con el campo vacío (o solo espacios) no hay nada que buscar
    if (!text) return
    navigate(`/buscar?q=${encodeURIComponent(text)}`)
  }

  return (
    <aside className={styles.column}>
      <form role="search" className={styles.search} onSubmit={handleSearch}>
        <span aria-hidden="true">🔎</span>
        <input
          type="search"
          className={styles.searchInput}
          aria-label={t("search.label")}
          placeholder={t("search.placeholder")}
          value={query}
          onChange={(event) => setQuery(event.target.value)}
        />
      </form>

      <section className={styles.box}>
        <h2 className={styles.boxTitle}>{t("whoToFollow.title")}</h2>
        <ul className={styles.suggestions}>
          {getWhoToFollow().map((user) => (
            <SuggestedUser key={user.id} user={user} />
          ))}
        </ul>
      </section>

      <section className={styles.box}>
        <h2 className={styles.boxTitle}>{t("canvasBox.title")}</h2>
        <p className={styles.soon}>{t("canvasBox.soon")}</p>
      </section>
    </aside>
  )
}
