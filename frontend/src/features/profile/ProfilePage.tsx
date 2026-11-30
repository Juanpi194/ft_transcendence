import { useState } from "react"
import { useNavigate, useParams } from "react-router"
import { useTranslation } from "react-i18next"
import { useSessionTweets } from "../../app/sessionTweetsContext"
import { Button } from "../../components/Button"
import { EmptyState } from "../../components/EmptyState"
import { Tabs } from "../../components/Tabs"
import { CURRENT_USERNAME, getUser, getUserLikes, getUserTweets } from "../../mocks"
import { mergeSessionTweets } from "../feed/feedMerge"
import { TweetCard } from "../tweets/TweetCard"
import { ProfileHeader } from "./ProfileHeader"
import styles from "./ProfilePage.module.css"

type ProfileTab = "tweets" | "likes"

// Lee el nombre de la dirección (/u/:username). La `key` hace que, al pasar de
// /u/juanpi a /u/marta (la ruta es la misma y React reutilizaría el componente),
// todo empiece de cero: la pestaña, el Seguir y los me gusta no se arrastran.
// En minúsculas para que /u/EDU y /u/edu sean el mismo perfil y no se reinicie.
export function ProfileRoute() {
  // Sin nombre, getUser("") no encuentra a nadie y sale «Este usuario no existe»
  const { username = "" } = useParams()
  return <ProfilePage key={username.toLowerCase()} username={username} />
}

export function ProfilePage({ username }: { username: string }) {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { sessionTweets } = useSessionTweets()
  // Pestaña activa: estado local, como en HomePage
  const [tab, setTab] = useState<ProfileTab>("tweets")

  const user = getUser(username)
  if (!user) return <EmptyState>{t("profile.notFound")}</EmptyState>

  const isMe = user.username === CURRENT_USERNAME
  // Lo publicado en esta sesión solo se añade a mi perfil
  const userItems = getUserTweets(user.username)
  const items = isMe ? mergeSessionTweets(userItems, sessionTweets) : userItems
  // Los retweets no cuentan: el número es de tweets propios
  const tweetCount = items.filter((item) => item.kind === "tweet").length
  const likes = getUserLikes(user.username)

  const tabs: { id: ProfileTab; label: string }[] = [
    { id: "tweets", label: t("profile.tabTweets") },
    { id: "likes", label: t("profile.tabLikes") },
  ]

  return (
    <>
      <header className={styles.topBar}>
        <Button variant="ghost" aria-label={t("common.back")} onClick={() => navigate(-1)}>
          <span className={styles.arrow}>←</span>
        </Button>
        <div>
          <h1 className={styles.title}>{user.displayName}</h1>
          <p className={styles.count}>{t("profile.tweetCount", { count: tweetCount })}</p>
        </div>
      </header>

      <ProfileHeader user={user} isMe={isMe} />

      <Tabs tabs={tabs} active={tab} onChange={setTab} />

      {/* Solo se pinta el panel de la pestaña activa, con el nombre de la pestaña para el lector de pantalla */}
      <div role="tabpanel" aria-label={tabs.find((x) => x.id === tab)?.label}>
        {tab === "tweets" &&
          (items.length === 0 ? (
            <EmptyState>{t("profile.noTweets")}</EmptyState>
          ) : (
            items.map((item) => (
              // Un mismo tweet puede salir varias veces (el original y cada retweet), por eso la clave lleva también el tipo y la fecha
              <TweetCard
                key={`${item.kind}-${item.tweet.id}-${item.at}`}
                tweet={item.tweet}
                retweetedBy={item.kind === "retweet" ? item.by : undefined}
              />
            ))
          ))}

        {tab === "likes" &&
          (likes.length === 0 ? (
            <EmptyState>{t("profile.noLikes")}</EmptyState>
          ) : (
            likes.map((tweet) => <TweetCard key={tweet.id} tweet={tweet} />)
          ))}
      </div>
    </>
  )
}
