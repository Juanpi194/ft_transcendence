import { useEffect, useMemo, useRef, useState } from "react"
import { Link } from "react-router"
import { useTranslation } from "react-i18next"
import { Avatar } from "../../../components/Avatar"
import { EmptyState } from "../../../components/EmptyState"
import { interactionCount } from "../../../lib/counts"
import { formatTimeAgo } from "../../../lib/time"
import { getForYouTweets } from "../../../mocks"
import type { Tweet } from "../../../types"
import { TweetActions } from "../../tweets/TweetActions"
import { heatById, layoutTiles, tileSize } from "./layout"
import type { TileRect } from "./layout"
import styles from "./ForYouMap.module.css"

// Para decidir cuántas líneas de texto caben en un rectángulo grande hay que
// saber lo que ocupa todo lo demás. Estos números salen de ForYouMap.module.css
// (bordes, relleno, la línea del @usuario, la del número y los huecos): si
// cambias allí el relleno o el tamaño de letra, cámbialos aquí también.
const TILE_FIXED_HEIGHT = 60
const TEXT_LINE_HEIGHT = 19.5

export function ForYouMap() {
  const { t } = useTranslation()
  // La lista se calcula una sola vez: así no cambia mientras estás en la página
  // (y los me gusta no recalculan los tamaños, como pide el diseño).
  const [tweets] = useState(() => getForYouTweets())
  const heat = useMemo(() => heatById(tweets), [tweets])
  const [expandedId, setExpandedId] = useState<string | null>(null)
  // Rectángulo que acaba de cerrarse: su botón vuelve a crearse y recibe el foco
  const [refocusId, setRefocusId] = useState<string | null>(null)
  const [size, setSize] = useState({ width: 0, height: 0 })
  const mapRef = useRef<HTMLDivElement>(null)

  // Medimos el contenedor del mapa y volvemos a medirlo cada vez que cambia de
  // tamaño (por ejemplo, al redimensionar la ventana). La primera medida llega
  // justo después del primer render; mientras tanto el mapa mide 0 y no se pinta nada.
  useEffect(() => {
    const map = mapRef.current
    if (!map) return
    const observer = new ResizeObserver((entries) => {
      const { width, height } = entries[0].contentRect
      setSize({ width, height })
    })
    observer.observe(map)
    return () => observer.disconnect()
  }, [])

  const rects = useMemo(
    () => layoutTiles(tweets, size.width, size.height, expandedId),
    [tweets, size, expandedId],
  )
  // layoutTiles devuelve los rectángulos ordenados por peso, no como los tweets.
  // Aquí los buscamos por id y se pintan siempre en el orden de `tweets`.
  const rectById = useMemo(() => new Map(rects.map((rect) => [rect.id, rect] as const)), [rects])

  function openTile(id: string) {
    setRefocusId(null)
    setExpandedId(id)
  }

  function closeTile(id: string) {
    setRefocusId(id)
    setExpandedId(null)
  }

  if (tweets.length === 0) return <EmptyState>{t("map.empty")}</EmptyState>

  return (
    <div>
      <p className={styles.period}>{t("home.period")}</p>

      <div ref={mapRef} className={styles.map}>
        {tweets.map((tweet) => {
          const rect = rectById.get(tweet.id)
          if (!rect) return null
          const expanded = tweet.id === expandedId
          // De gris azulado a azul según su racha. El color va en línea porque
          // depende de cada tweet. Se pone con backgroundColor y no con el atajo
          // `background`: el atajo reinicia background-clip a border-box, y
          // el color se pintaría también bajo el borde transparente del CSS
          // (que es lo que deja el hueco entre rectángulos).
          const percent = Math.round((heat.get(tweet.id) ?? 0) * 100)

          // Este <div> es siempre el mismo elemento, esté el rectángulo
          // expandido o no, y se pinta siempre en el mismo orden: por eso el
          // navegador anima el cambio de left/top/width/height. Si React lo
          // recreara o lo cambiara de sitio en el DOM, saltaría sin animación.
          return (
            <div
              key={tweet.id}
              className={styles.tile}
              style={{
                left: rect.x,
                top: rect.y,
                width: rect.width,
                height: rect.height,
                backgroundColor: `color-mix(in srgb, var(--color-heat-hot) ${percent}%, var(--color-heat-cold))`,
              }}
            >
              {expanded ? (
                <ExpandedTweet tweet={tweet} onClose={() => closeTile(tweet.id)} />
              ) : (
                <TileButton
                  tweet={tweet}
                  rect={rect}
                  autoFocus={tweet.id === refocusId}
                  onOpen={() => openTile(tweet.id)}
                />
              )}
            </div>
          )
        })}
      </div>

      <div className={styles.legend}>
        <span>{t("map.legendCold")}</span>
        <div className={styles.legendBar} aria-hidden="true" />
        <span>{t("map.legendHot")}</span>
      </div>
    </div>
  )
}

type TileButtonProps = {
  tweet: Tweet
  rect: TileRect
  autoFocus: boolean
  onOpen: () => void
}

// El rectángulo cerrado: un botón que ocupa todo el hueco. Cuánto enseña
// depende de lo grande que sea.
function TileButton({ tweet, rect, autoFocus, onOpen }: TileButtonProps) {
  const { t } = useTranslation()
  const size = tileSize(rect)
  const count = interactionCount(tweet)
  const label = t("map.tileLabel", {
    username: tweet.author.username,
    text: tweet.text,
    interactions: t("map.interactions", { count }),
  })
  // Líneas de texto que caben sin que se vea media línea cortada. Mínimo 1:
  // un rectángulo grande siempre tiene sitio para una.
  const lines = Math.max(1, Math.floor((rect.height - TILE_FIXED_HEIGHT) / TEXT_LINE_HEIGHT))

  // aria-label con el contenido completo y title con lo mismo: el título es lo
  // que sale al pasar el ratón, así que ahí se lee el tweet entero aunque el
  // rectángulo lo haya recortado.
  return (
    <button
      type="button"
      className={`${styles.tileButton} ${styles[size]}`}
      aria-label={label}
      title={label}
      autoFocus={autoFocus}
      onClick={onOpen}
    >
      {(size === "medium" || size === "large") && (
        <span className={styles.username}>@{tweet.author.username}</span>
      )}
      {size === "large" && (
        // WebkitLineClamp: máximo `lines` líneas y puntos suspensivos al final
        <span className={styles.text} style={{ WebkitLineClamp: lines }}>
          {tweet.text}
        </span>
      )}
      {/* Diminuto: sin texto. El rectángulo sigue siendo un botón y su
          aria-label y title llevan el tweet completo. */}
      {size !== "tiny" && (
        <span className={styles.count}>
          {size === "large" ? t("map.interactions", { count }) : count}
        </span>
      )}
    </button>
  )
}

type ExpandedTweetProps = {
  tweet: Tweet
  onClose: () => void
}

// El rectángulo expandido: el tweet completo. Es un <article> y no un botón
// porque dentro hay otros botones y enlaces.
function ExpandedTweet({ tweet, onClose }: ExpandedTweetProps) {
  const { t } = useTranslation()
  const articleRef = useRef<HTMLElement>(null)
  const { author } = tweet

  // El botón en el que se pulsó desaparece al expandir (el rectángulo cambia
  // de contenido), así que el foco se perdería. Lo llevamos al tweet para que
  // quien usa teclado siga ahí. tabIndex -1: se puede enfocar con código, pero
  // no es una parada más del Tab.
  useEffect(() => {
    articleRef.current?.focus()
  }, [])

  return (
    <article ref={articleRef} tabIndex={-1} className={styles.expanded}>
      {/* Va fuera del flujo, arriba a la derecha del rectángulo, para que no
          se mueva si el contenido hace scroll. Es lo primero del artículo
          para que el Tab lo encuentre en el mismo orden en que se ve. */}
      <button type="button" className={styles.close} aria-label={t("common.close")} onClick={onClose}>
        <span aria-hidden="true">✕</span>
      </button>

      <header className={styles.author}>
        <Avatar user={author} />
        <div className={styles.authorText}>
          <strong>{author.displayName}</strong>
          <div className={styles.meta}>
            <Link to={`/u/${author.username}`} className={styles.link}>
              @{author.username}
            </Link>
            <span aria-hidden="true">·</span>
            <time dateTime={tweet.createdAt}>{formatTimeAgo(tweet.createdAt)}</time>
          </div>
        </div>
      </header>

      <p className={styles.fullText}>{tweet.text}</p>

      {tweet.imageUrl && <img className={styles.image} src={tweet.imageUrl} alt="" />}

      {/* Barra blanca: los botones de TweetActions están pensados para fondo
          claro (gris, verde y rosa) y sobre el azul no se leerían. */}
      <div className={styles.actions}>
        <TweetActions tweet={tweet} />
      </div>

      {/* Sin respuestas no hay nada que ver ahí, y el botón 💬 de arriba ya
          lleva a la página del tweet para ser el primero en responder. */}
      {tweet.replyCount > 0 && (
        <Link to={`/tweet/${tweet.id}`} className={styles.viewReplies}>
          {t("tweet.viewReplies", { count: tweet.replyCount })}
        </Link>
      )}
    </article>
  )
}
