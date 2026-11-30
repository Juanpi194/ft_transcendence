import type { MouseEvent } from "react"
import { Link, useNavigate } from "react-router"
import { useTranslation } from "react-i18next"
import { Avatar } from "../../components/Avatar"
import { formatTimeAgo } from "../../lib/time"
import type { Tweet, User } from "../../types"
import { TweetActions } from "./TweetActions"
import styles from "./TweetCard.module.css"

type TweetCardProps = {
  tweet: Tweet
  // Quién lo retuiteó, si en la lista aparece como retweet
  retweetedBy?: User
}

export function TweetCard({ tweet, retweetedBy }: TweetCardProps) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { author } = tweet

  function openTweet() {
    // Si el usuario acaba de seleccionar texto arrastrando el ratón, el clic
    // al soltar no debe abrir el tweet: estaba copiando, no navegando.
    if (window.getSelection()?.toString()) return
    navigate(`/tweet/${tweet.id}`)
  }

  // El enlace está dentro de la tarjeta, que se abre al hacer clic en ella:
  // sin stopPropagation, ir al perfil abriría también el tweet.
  function stopPropagation(event: MouseEvent) {
    event.stopPropagation()
  }

  // La tarjeta no es un <a> porque dentro hay otros enlaces y botones, y un
  // elemento interactivo dentro de otro no es válido. Quien usa teclado llega
  // al tweet con el botón de responder y al perfil con el @usuario.
  return (
    <article className={styles.card} onClick={openTweet}>
      <Avatar user={author} />

      <div className={styles.body}>
        {retweetedBy && (
          <p className={styles.retweetedBy}>
            <span aria-hidden="true">🔁 </span>
            {t("tweet.retweetedBy", { name: retweetedBy.displayName })}
          </p>
        )}

        <div className={styles.header}>
          <strong className={styles.name}>{author.displayName}</strong>
          <Link to={`/u/${author.username}`} className={styles.username} onClick={stopPropagation}>
            @{author.username}
          </Link>
          <span className={styles.muted} aria-hidden="true">·</span>
          <time className={styles.muted} dateTime={tweet.createdAt}>
            {formatTimeAgo(tweet.createdAt)}
          </time>
        </div>

        <p className={styles.text}>{tweet.text}</p>

        {tweet.imageUrl && <img className={styles.image} src={tweet.imageUrl} alt="" />}

        <TweetActions tweet={tweet} />
      </div>
    </article>
  )
}
