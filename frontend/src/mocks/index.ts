import type { FeedItem, Tweet, User } from "../types"
import { data } from "./data"
import {
  findUser,
  isFollowingIn,
  selectFollowingFeed,
  selectForYou,
  selectReplies,
  selectTweet,
  selectUserLikes,
  selectUserTweets,
  selectWhoToFollow,
} from "./queries"

// Lo que importan los componentes. Son las consultas de queries.ts ya "atadas"
// a los datos de data.ts y al usuario actual, así que los componentes no
// tienen que pasar `data` ni `me` cada vez. Cuando llegue el backend, solo
// hay que cambiar el cuerpo de estas funciones (y sus nombres se quedan).

// Mientras no haya login, la app siempre actúa como edu.
export const CURRENT_USERNAME = "edu"

export function getCurrentUser(): User {
  const user = findUser(data, CURRENT_USERNAME)
  // Solo pasaría si alguien borra a edu de data.ts; data.test.ts lo vigila.
  if (!user) throw new Error(`El usuario actual (${CURRENT_USERNAME}) no existe en los datos falsos`)
  return user
}

// Devuelve undefined si no existe, para que la página enseñe "no existe".
export function getUser(username: string): User | undefined {
  return findUser(data, username)
}

export function getTweet(id: string): Tweet | undefined {
  return selectTweet(data, id, CURRENT_USERNAME)
}

export function getReplies(tweetId: string): Tweet[] {
  return selectReplies(data, tweetId, CURRENT_USERNAME)
}

export function getFollowingFeed(): FeedItem[] {
  return selectFollowingFeed(data, CURRENT_USERNAME)
}

// `now` solo se pasa en tests; en la app se usa la hora real.
export function getForYouTweets(now: number = Date.now()): Tweet[] {
  return selectForYou(data, CURRENT_USERNAME, now)
}

export function getUserTweets(username: string): FeedItem[] {
  return selectUserTweets(data, username, CURRENT_USERNAME)
}

export function getUserLikes(username: string): Tweet[] {
  return selectUserLikes(data, username, CURRENT_USERNAME)
}

export function getWhoToFollow(): User[] {
  return selectWhoToFollow(data, CURRENT_USERNAME)
}

// ¿Lo sigue el usuario actual?
export function isFollowing(username: string): boolean {
  return isFollowingIn(data, CURRENT_USERNAME, username)
}
