import type { Tweet } from "../types"

// Contador que incluye "lo mío" (mi me gusta, mi retweet, mi seguir) sin
// duplicarlo. El dato falso ya puede venir con mi acción contada
// (`initiallyMine`), así que primero la quitamos y luego sumamos la de ahora.
// `Math.max(0, ...)` evita un contador negativo si el dato es incoherente
// (por ejemplo 0 me gusta pero `likedByMe: true`).
export function countWithMine(initialCount: number, initiallyMine: boolean, mineNow: boolean): number {
  return Math.max(0, initialCount - (initiallyMine ? 1 : 0)) + (mineNow ? 1 : 0)
}

// Total de interacciones de un tweet: me gusta + respuestas + retweets.
export function interactionCount(t: Pick<Tweet, "likeCount" | "replyCount" | "retweetCount">): number {
  return t.likeCount + t.replyCount + t.retweetCount
}
