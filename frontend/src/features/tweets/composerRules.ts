import type { Tweet, User } from "../../types"

// Lógica pura del compositor (sin React): cuánto mide un tweet, si se puede
// publicar y cómo se crea el tweet que se guarda en la sesión.

export const MAX_TWEET_LENGTH = 280

// Cuenta lo que se va a publicar: el texto sin los espacios de los extremos
// (al publicar se recortan) y por puntos de código, no por `.length`. Con
// `.length` un emoji como 🎉 contaría 2 (en JavaScript los emojis ocupan dos
// unidades de 16 bits); `Array.from` recorre por puntos de código y cuenta 1.
// Medir el texto ya recortado hace que el contador y el botón Publicar siempre
// estén de acuerdo con el tweet que de verdad se crea.
export function tweetLength(text: string): number {
  return Array.from(text.trim()).length
}

// No se publica texto vacío (ni solo espacios o saltos de línea) ni pasado del límite.
export function canPublish(text: string): boolean {
  const length = tweetLength(text)
  return length > 0 && length <= MAX_TWEET_LENGTH
}

type NewSessionTweet = {
  id: string
  text: string
  author: User
  // La hora en milisegundos se pasa de fuera (en vez de llamar aquí a
  // Date.now()) para que los tests puedan fijarla.
  now: number
  replyToId?: string
}

// Un tweet recién publicado: sin me gusta, respuestas ni retweets, y por eso
// sin interacciones en la última hora.
export function createSessionTweet({ id, text, author, now, replyToId }: NewSessionTweet): Tweet {
  return {
    id,
    author,
    text: text.trim(),
    createdAt: new Date(now).toISOString(),
    likeCount: 0,
    replyCount: 0,
    retweetCount: 0,
    likedByMe: false,
    retweetedByMe: false,
    replyToId,
    interactionsLastHour: 0,
  }
}
