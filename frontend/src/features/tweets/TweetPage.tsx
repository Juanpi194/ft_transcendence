import { Link, useNavigate, useParams } from "react-router"
import { useTranslation } from "react-i18next"
import { useSessionTweets } from "../../app/sessionTweetsContext"
import { Avatar } from "../../components/Avatar"
import { Button } from "../../components/Button"
import { EmptyState } from "../../components/EmptyState"
import { formatFullDate } from "../../lib/time"
import { getReplies, getTweet } from "../../mocks"
import { Composer } from "./Composer"
import { TweetActions } from "./TweetActions"
import { TweetCard } from "./TweetCard"
import styles from "./TweetPage.module.css"

// Lee el id de la dirección (/tweet/:id). La `key` hace que, al pasar de un
// tweet a una de sus respuestas (la ruta es la misma y React reutilizaría el
// componente), todo empiece de cero: el me gusta, el retweet y lo escrito en
// el compositor no se arrastran al otro tweet.
export function TweetRoute() {
  // Sin id, getTweet("") no encuentra nada y sale «Este tweet no existe»
  const { id = "" } = useParams()
  return <TweetPage key={id} id={id} />
}

export function TweetPage({ id }: { id: string }) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { sessionTweets } = useSessionTweets()

  // Un tweet publicado en esta sesión no está en los datos falsos, pero
  // también tiene su página
  const tweet = getTweet(id) ?? sessionTweets.find((item) => item.id === id)
  if (!tweet) return <EmptyState>{t("tweet.notFound")}</EmptyState>

  // Las respuestas de la sesión llegan con la más nueva primero; se les da la
  // vuelta para que, como en las demás, la más antigua quede arriba y lo
  // último que se responde salga al final de la lista.
  const sessionReplies = sessionTweets.filter((item) => item.replyToId === id).reverse()
  const replies = [...getReplies(id), ...sessionReplies]
  const { author } = tweet

  return (
    <>
      <header className={styles.topBar}>
        <Button variant="ghost" aria-label={t("common.back")} onClick={() => navigate(-1)}>
          <span className={styles.arrow}>←</span>
        </Button>
        <h1 className={styles.title}>{t("tweet.title")}</h1>
      </header>

      {/* El tweet principal no es un TweetCard: aquí ya estamos en su página,
          así que no debe abrirse al hacer clic */}
      <article className={styles.main}>
        <div className={styles.author}>
          <Avatar user={author} size="lg" />
          <div className={styles.names}>
            <strong className={styles.name}>{author.displayName}</strong>
            <Link to={`/u/${author.username}`} className={styles.username}>
              @{author.username}
            </Link>
          </div>
        </div>

        <p className={styles.text}>{tweet.text}</p>

        {tweet.imageUrl && <img className={styles.image} src={tweet.imageUrl} alt="" />}

        <time className={styles.date} dateTime={tweet.createdAt}>
          {formatFullDate(tweet.createdAt)}
        </time>

        <div className={styles.actions}>
          <TweetActions tweet={tweet} />
        </div>
      </article>

      <div className={styles.composer}>
        <Composer mode="reply" replyToId={id} />
      </div>

      {replies.length === 0 ? (
        <EmptyState>{t("tweet.noReplies")}</EmptyState>
      ) : (
        replies.map((reply) => <TweetCard key={reply.id} tweet={reply} />)
      )}
    </>
  )
}
