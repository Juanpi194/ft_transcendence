import { interactionCount } from "../lib/counts"
import type { FeedItem, Tweet, User } from "../types"

// Consultas sobre los datos falsos. Son funciones PURAS: reciben los datos como
// argumento en vez de importarlos, así los tests las prueban con datos pequeños
// y, cuando exista el backend, se sustituyen por llamadas a la API.

// Un tweet "en bruto": el autor es solo su username y no sabe nada de "mí"
// (likedByMe y retweetedByMe se calculan al consultar, según quién pregunta).
// Los contadores ya incluyen las acciones que aparecen en `likes` y `retweets`.
export type MockTweet = Omit<Tweet, "author" | "likedByMe" | "retweetedByMe"> & { author: string } // username

export type MockData = {
  users: User[]
  tweets: MockTweet[]
  follows: { follower: string; followee: string }[]
  likes: { username: string; tweetId: string }[]
  retweets: { by: string; tweetId: string; at: string }[]
}

const HOUR = 3600_000
const FOR_YOU_WINDOW = 24 * HOUR
const FOR_YOU_LIMIT = 30
const WHO_TO_FOLLOW_LIMIT = 3

// ---------- Ayudantes internos ----------

// Fecha ISO -> milisegundos, para comparar y ordenar sin depender del formato.
const time = (iso: string) => Date.parse(iso)

const newestFirst = (a: { at: string }, b: { at: string }) => time(b.at) - time(a.at)

// Usernames que sigue `follower`.
function followeesOf(data: MockData, follower: string): string[] {
  return data.follows.filter((f) => f.follower === follower).map((f) => f.followee)
}

// Convierte un tweet en bruto en un `Tweet` completo: pone el objeto `User` del
// autor y calcula lo "mío" a partir de `likes` y `retweets`.
// Si el autor no existe (dato roto) devuelve undefined: la lista lo salta en
// vez de romper la pantalla. El test de integridad de data.ts evita que pase.
function toTweet(data: MockData, mock: MockTweet, me: string): Tweet | undefined {
  const author = findUser(data, mock.author)
  if (!author) return undefined
  return {
    ...mock,
    author,
    likedByMe: data.likes.some((l) => l.username === me && l.tweetId === mock.id),
    retweetedByMe: data.retweets.some((r) => r.by === me && r.tweetId === mock.id),
  }
}

function toTweets(data: MockData, mocks: MockTweet[], me: string): Tweet[] {
  return mocks.map((m) => toTweet(data, m, me)).filter((t) => t !== undefined)
}

function toTweetItem(data: MockData, mock: MockTweet, me: string): FeedItem | undefined {
  const tweet = toTweet(data, mock, me)
  return tweet && { kind: "tweet", tweet, at: tweet.createdAt }
}

function toRetweetItem(data: MockData, retweet: MockData["retweets"][number], me: string): FeedItem | undefined {
  const by = findUser(data, retweet.by)
  const original = data.tweets.find((t) => t.id === retweet.tweetId)
  // Las respuestas no salen en las listas, ni siquiera retuiteadas.
  if (!by || !original || original.replyToId) return undefined
  const tweet = toTweet(data, original, me)
  return tweet && { kind: "retweet", by, tweet, at: retweet.at }
}

// Los tweets propios (sin respuestas) y los retweets de `usernames`, mezclados
// y con lo más nuevo primero. Lo usan "Siguiendo" y la pestaña Tweets de un perfil.
// Si un tweet está a la vez como tweet y como retweet de alguien, sale dos
// veces (como en Twitter): no hay que quitar duplicados.
function feedItemsOf(data: MockData, usernames: string[], me: string): FeedItem[] {
  const tweetItems = data.tweets
    .filter((t) => !t.replyToId && usernames.includes(t.author))
    .map((t) => toTweetItem(data, t, me))
  const retweetItems = data.retweets
    .filter((r) => usernames.includes(r.by))
    .map((r) => toRetweetItem(data, r, me))
  return [...tweetItems, ...retweetItems].filter((i) => i !== undefined).sort(newestFirst)
}

// ---------- Consultas ----------

// Sin distinguir mayúsculas: /u/EDU tiene que encontrar a "edu".
export function findUser(data: MockData, username: string): User | undefined {
  const wanted = username.toLowerCase()
  return data.users.find((u) => u.username.toLowerCase() === wanted)
}

export function isFollowingIn(data: MockData, follower: string, followee: string): boolean {
  const a = follower.toLowerCase()
  const b = followee.toLowerCase()
  return data.follows.some((f) => f.follower.toLowerCase() === a && f.followee.toLowerCase() === b)
}

export function selectTweet(data: MockData, id: string, me: string): Tweet | undefined {
  const mock = data.tweets.find((t) => t.id === id)
  return mock && toTweet(data, mock, me)
}

// Las respuestas se leen como una conversación: la más antigua arriba.
export function selectReplies(data: MockData, tweetId: string, me: string): Tweet[] {
  const replies = data.tweets.filter((t) => t.replyToId === tweetId)
  return toTweets(data, replies, me).sort((a, b) => time(a.createdAt) - time(b.createdAt))
}

// "Siguiendo": lo mío y lo de la gente que sigo.
export function selectFollowingFeed(data: MockData, me: string): FeedItem[] {
  return feedItemsOf(data, [me, ...followeesOf(data, me)], me)
}

// "Para ti": tweets de las últimas 24 h, los de más interacciones primero.
// `now` es un parámetro para poder probarlo con una hora fija.
export function selectForYou(data: MockData, me: string, now: number): Tweet[] {
  const recent = data.tweets.filter((t) => !t.replyToId && now - time(t.createdAt) <= FOR_YOU_WINDOW)
  return toTweets(data, recent, me)
    .sort(
      (a, b) =>
        interactionCount(b) - interactionCount(a) || // más interacciones primero
        time(b.createdAt) - time(a.createdAt), // si empatan, el más nuevo
    )
    .slice(0, FOR_YOU_LIMIT)
}

// Pestaña "Tweets" de un perfil. Un usuario que no existe da lista vacía.
export function selectUserTweets(data: MockData, username: string, me: string): FeedItem[] {
  const user = findUser(data, username)
  return user ? feedItemsOf(data, [user.username], me) : []
}

// Pestaña "Me gusta" de un perfil. Un me gusta no guarda fecha, así que se
// ordena por la fecha del propio tweet (el más nuevo primero).
export function selectUserLikes(data: MockData, username: string, me: string): Tweet[] {
  const user = findUser(data, username)
  if (!user) return []
  const likedIds = data.likes.filter((l) => l.username === user.username).map((l) => l.tweetId)
  const liked = data.tweets.filter((t) => likedIds.includes(t.id))
  return toTweets(data, liked, me).sort((a, b) => time(b.createdAt) - time(a.createdAt))
}

// "A quién seguir": los más seguidos entre quienes no soy yo ni sigo ya.
// Sin azar, para que la lista sea estable entre renders.
export function selectWhoToFollow(data: MockData, me: string): User[] {
  const followed = followeesOf(data, me)
  return data.users
    .filter((u) => u.username !== me && !followed.includes(u.username))
    .sort((a, b) => b.followersCount - a.followersCount)
    .slice(0, WHO_TO_FOLLOW_LIMIT)
}
