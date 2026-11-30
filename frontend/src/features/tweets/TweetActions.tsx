import { useState } from "react"
import type { MouseEvent } from "react"
import { useNavigate } from "react-router"
import { useTranslation } from "react-i18next"
import { countWithMine } from "../../lib/counts"
import type { Tweet } from "../../types"
import styles from "./TweetActions.module.css"

type TweetActionsProps = {
  tweet: Tweet
}

// Los tres botones de abajo de un tweet: responder, retuitear y me gusta.
// El retweet y el me gusta solo existen aquí, en el estado local; cuando haya
// backend, aquí es donde se llamará a la API.
export function TweetActions({ tweet }: TweetActionsProps) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [retweeted, setRetweeted] = useState(tweet.retweetedByMe)
  const [liked, setLiked] = useState(tweet.likedByMe)

  // Los números no son estado: se recalculan en cada render a partir de
  // `retweeted` y `liked` (countWithMine evita duplicar mi acción si el tweet
  // ya venía marcado).
  const retweetCount = countWithMine(tweet.retweetCount, tweet.retweetedByMe, retweeted)
  const likeCount = countWithMine(tweet.likeCount, tweet.likedByMe, liked)

  // Los botones están dentro de la tarjeta, que se abre al hacer clic en ella.
  // stopPropagation impide que el clic llegue a la tarjeta y abra el tweet.
  function handleReply(event: MouseEvent) {
    event.stopPropagation()
    navigate(`/tweet/${tweet.id}`)
  }

  function handleRetweet(event: MouseEvent) {
    event.stopPropagation()
    setRetweeted((prev) => !prev)
  }

  function handleLike(event: MouseEvent) {
    event.stopPropagation()
    setLiked((prev) => !prev)
  }

  // Los iconos (emojis) son decoración: el nombre del botón lo da aria-label.
  // El nombre es siempre el mismo (solo cambia el número) y el estado
  // activado/desactivado lo anuncia aria-pressed: si el nombre también
  // cambiara a "Quitar me gusta", el lector diría "Quitar me gusta, pulsado".
  return (
    <div className={styles.actions}>
      <button
        type="button"
        className={styles.button}
        aria-label={t("tweet.replyLabel", { count: tweet.replyCount })}
        onClick={handleReply}
      >
        <span aria-hidden="true">💬</span>
        <span>{tweet.replyCount}</span>
      </button>

      <button
        type="button"
        className={`${styles.button} ${styles.retweet}`}
        aria-label={t("tweet.retweetLabel", { count: retweetCount })}
        aria-pressed={retweeted}
        onClick={handleRetweet}
      >
        <span aria-hidden="true">🔁</span>
        <span>{retweetCount}</span>
      </button>

      <button
        type="button"
        className={`${styles.button} ${styles.like}`}
        aria-label={t("tweet.likeLabel", { count: likeCount })}
        aria-pressed={liked}
        onClick={handleLike}
      >
        <span aria-hidden="true">{liked ? "♥" : "♡"}</span>
        <span>{likeCount}</span>
      </button>
    </div>
  )
}
