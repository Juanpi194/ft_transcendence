import type { FeedItem, Tweet } from "../../types"

// Junta lo que el usuario ha publicado en esta sesión con la lista de
// «Siguiendo». `sessionTweets` llega con el más nuevo primero, así que basta
// con ponerlos delante en ese mismo orden: acaban de publicarse, así que son
// más nuevos que cualquier cosa de la lista.
export function mergeSessionTweets(items: FeedItem[], sessionTweets: Tweet[]): FeedItem[] {
  // Una respuesta no es un tweet de la lista: su sitio es la página del tweet al que responde
  const own: FeedItem[] = sessionTweets
    .filter((tweet) => tweet.replyToId === undefined)
    .map((tweet) => ({ kind: "tweet", tweet, at: tweet.createdAt }))
  return [...own, ...items]
}
