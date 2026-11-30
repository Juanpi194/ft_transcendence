import { createContext, useContext } from "react"
import type { Tweet } from "../types"

export type SessionTweetsValue = {
  // Tweets publicados en esta sesión, el más nuevo primero
  sessionTweets: Tweet[]
  publish: (text: string, replyToId?: string) => Tweet
}

// Vive en su propio archivo (sin componentes) para que SessionTweetsProvider.tsx
// solo exporte un componente y Vite pueda refrescar la página sin recargarla.
export const SessionTweetsContext = createContext<SessionTweetsValue | null>(null)

export function useSessionTweets(): SessionTweetsValue {
  const value = useContext(SessionTweetsContext)
  // Un error claro ahora evita un "cannot read properties of null" más tarde
  if (!value) throw new Error("useSessionTweets solo se puede usar dentro de <SessionTweetsProvider>")
  return value
}
