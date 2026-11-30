import { useRef, useState, type ReactNode } from "react"
import { getCurrentUser } from "../mocks"
import type { Tweet } from "../types"
import { SessionTweetsContext } from "./sessionTweetsContext"

type SessionTweetsProviderProps = {
  children: ReactNode
}

// Guarda los tweets que el usuario publica mientras la app está abierta.
// Todavía no hay backend, así que se pierden al recargar la página.
export function SessionTweetsProvider({ children }: SessionTweetsProviderProps) {
  const [sessionTweets, setSessionTweets] = useState<Tweet[]>([])
  // Cuenta cuántos se han publicado para dar a cada uno un id distinto. Es una
  // ref y no un estado porque no hay que volver a pintar nada al cambiarla.
  const publishedCount = useRef(0)

  function publish(text: string, replyToId?: string): Tweet {
    publishedCount.current += 1
    const tweet: Tweet = {
      id: `session-${publishedCount.current}`,
      author: getCurrentUser(),
      text: text.trim(),
      createdAt: new Date().toISOString(),
      likeCount: 0,
      replyCount: 0,
      retweetCount: 0,
      likedByMe: false,
      retweetedByMe: false,
      replyToId,
      interactionsLastHour: 0,
    }
    // El más nuevo va primero. Con la forma de función (`prev`) no se pierde
    // ningún tweet aunque se publique dos veces seguidas antes de volver a pintar.
    setSessionTweets((prev) => [tweet, ...prev])
    return tweet
  }

  return <SessionTweetsContext value={{ sessionTweets, publish }}>{children}</SessionTweetsContext>
}
