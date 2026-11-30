import { useTranslation } from "react-i18next"
import { useSessionTweets } from "../../app/sessionTweetsContext"
import { EmptyState } from "../../components/EmptyState"
import { getFollowingFeed } from "../../mocks"
import { TweetCard } from "../tweets/TweetCard"
import { mergeSessionTweets } from "./feedMerge"

// La lista cronológica de «Siguiendo»: los datos de prueba y, delante, lo que
// el usuario ha publicado en esta sesión.
export function FollowingList() {
  const { t } = useTranslation()
  const { sessionTweets } = useSessionTweets()
  const items = mergeSessionTweets(getFollowingFeed(), sessionTweets)

  if (items.length === 0) return <EmptyState>{t("following.empty")}</EmptyState>

  return (
    <>
      {items.map((item) => (
        // Un mismo tweet puede salir varias veces (el original y cada retweet), por eso la clave lleva también el tipo y la fecha
        <TweetCard
          key={`${item.kind}-${item.tweet.id}-${item.at}`}
          tweet={item.tweet}
          retweetedBy={item.kind === "retweet" ? item.by : undefined}
        />
      ))}
    </>
  )
}
