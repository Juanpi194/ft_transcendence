import { describe, it, expect } from "vitest"
import { interactionCount } from "../lib/counts"
import type { User } from "../types"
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
  type MockData,
  type MockTweet,
} from "./queries"

// "Ahora" fijo: así los tests no dependen del reloj real.
const NOW = Date.parse("2026-11-30T12:00:00.000Z")
const ago = (minutes: number) => new Date(NOW - minutes * 60_000).toISOString()

function user(username: string, followersCount = 0): User {
  return {
    id: `u-${username}`,
    username,
    displayName: username,
    bio: "",
    campus: "42 Madrid",
    joinedAt: "2025-09-01T00:00:00.000Z",
    followersCount,
    followingCount: 0,
  }
}

// Un tweet con todo a 0; cada test cambia solo lo que le importa.
function tweet(id: string, author: string, minutes: number, extra: Partial<MockTweet> = {}): MockTweet {
  return {
    id,
    author,
    text: `texto de ${id}`,
    createdAt: ago(minutes),
    likeCount: 0,
    replyCount: 0,
    retweetCount: 0,
    interactionsLastHour: 0,
    ...extra,
  }
}

// edu solo sigue a juanpi. ana y marta no las sigue.
const data: MockData = {
  users: [user("edu"), user("juanpi"), user("ana", 5), user("marta", 50)],
  tweets: [
    tweet("t1", "juanpi", 120, { likeCount: 5, replyCount: 2, retweetCount: 1 }), // 8
    // r2 va antes que r1 en el array a propósito: el orden lo tiene que poner la consulta.
    tweet("r2", "juanpi", 40, { replyToId: "t1" }),
    tweet("r1", "ana", 100, { replyToId: "t1" }),
    tweet("t2", "edu", 180, { likeCount: 1, retweetCount: 1 }), // 2
    tweet("t3", "ana", 300, { likeCount: 10, replyCount: 3, retweetCount: 2 }), // 15
    tweet("t4", "marta", 30 * 60, { likeCount: 100 }), // hace 30 h: fuera de "Para ti"
    tweet("t5", "ana", 60, { likeCount: 2 }), // 2, empata con t2 pero es más nuevo
    tweet("t6", "edu", 200, { replyToId: "t3" }), // respuesta de edu
    tweet("t7", "ana", 24 * 60, { likeCount: 1 }), // justo hace 24 h: todavía entra
  ],
  follows: [
    { follower: "edu", followee: "juanpi" },
    { follower: "ana", followee: "edu" },
  ],
  likes: [
    { username: "edu", tweetId: "t1" },
    { username: "edu", tweetId: "t3" },
    { username: "ana", tweetId: "t2" },
  ],
  retweets: [
    { by: "juanpi", tweetId: "t2", at: ago(10) },
    { by: "ana", tweetId: "t1", at: ago(20) }, // ana no está en "Siguiendo" de edu
    { by: "edu", tweetId: "t3", at: ago(100) },
  ],
}

// 35 tweets recientes, el i-ésimo con i me gusta: los 30 mejores son del 34 al 5.
const manyTweetsData: MockData = {
  ...data,
  tweets: Array.from({ length: 35 }, (_, i) => tweet(`m${i}`, "juanpi", 10 + i, { likeCount: i })),
}

// "tipo:id" para comparar listas de FeedItem de un vistazo.
const labels = (items: ReturnType<typeof selectFollowingFeed>) => items.map((i) => `${i.kind}:${i.tweet.id}`)

describe("findUser / isFollowingIn", () => {
  it("findUser no distingue mayúsculas", () => expect(findUser(data, "EDU")?.username).toBe("edu"))
  it("findUser devuelve undefined si no existe", () => expect(findUser(data, "nadie")).toBeUndefined())
  it("isFollowingIn es dirigido: edu sigue a juanpi, pero no al revés", () => {
    expect(isFollowingIn(data, "edu", "juanpi")).toBe(true)
    expect(isFollowingIn(data, "juanpi", "edu")).toBe(false)
  })
  it("isFollowingIn tampoco distingue mayúsculas", () => expect(isFollowingIn(data, "EDU", "JuanPi")).toBe(true))
})

describe("selectTweet", () => {
  it("likedByMe y retweetedByMe salen de me", () => {
    expect(selectTweet(data, "t1", "edu")?.likedByMe).toBe(true)
    expect(selectTweet(data, "t1", "ana")?.likedByMe).toBe(false)
    expect(selectTweet(data, "t3", "edu")?.retweetedByMe).toBe(true)
    expect(selectTweet(data, "t3", "ana")?.retweetedByMe).toBe(false)
  })
  it("devuelve el autor como User completo", () => expect(selectTweet(data, "t1", "edu")?.author.username).toBe("juanpi"))
  it("también encuentra respuestas", () => expect(selectTweet(data, "r1", "edu")?.replyToId).toBe("t1"))
  it("devuelve undefined si el tweet no existe", () => expect(selectTweet(data, "zzz", "edu")).toBeUndefined())
})

describe("selectReplies", () => {
  it("respuestas: de la más antigua a la más nueva", () =>
    expect(selectReplies(data, "t1", "edu").map((t) => t.id)).toEqual(["r1", "r2"]))
  it("un tweet sin respuestas da lista vacía", () => expect(selectReplies(data, "t2", "edu")).toEqual([]))
})

describe("selectFollowingFeed", () => {
  it("Siguiendo: gente seguida + yo, sin respuestas, con retweets, más nuevo primero", () => {
    const items = selectFollowingFeed(data, "edu")
    expect(items.some((i) => i.tweet.replyToId)).toBe(false)
    expect(items.some((i) => i.kind === "retweet")).toBe(true)
    expect(
      items.every((i) => ["edu", "juanpi"].includes(i.kind === "retweet" ? i.by.username : i.tweet.author.username)),
    ).toBe(true)
    expect(items.map((i) => i.at)).toEqual([...items.map((i) => i.at)].sort().reverse())
  })
  it("orden y contenido exactos; un tweet y su retweet pueden salir los dos", () =>
    expect(labels(selectFollowingFeed(data, "edu"))).toEqual(["retweet:t2", "retweet:t3", "tweet:t1", "tweet:t2"]))
  it("at es la fecha del retweet (no la del tweet original)", () => {
    const first = selectFollowingFeed(data, "edu")[0]
    expect(first.at).toBe(ago(10))
  })
})

describe("selectForYou", () => {
  it("Para ti: solo últimas 24 h, sin respuestas, ordenado por interacciones, máximo 30", () => {
    const list = selectForYou(data, "edu", NOW)
    expect(list.every((t) => NOW - Date.parse(t.createdAt) <= 24 * 3600_000)).toBe(true)
    expect(list.some((t) => t.replyToId)).toBe(false)
    expect(list.map(interactionCount)).toEqual([...list.map(interactionCount)].sort((a, b) => b - a))
    expect(selectForYou(manyTweetsData, "edu", NOW)).toHaveLength(30)
  })
  it("orden exacto: empata por interacciones y gana el más nuevo; t4 (30 h) queda fuera", () =>
    expect(selectForYou(data, "edu", NOW).map((t) => t.id)).toEqual(["t3", "t1", "t5", "t2", "t7"]))
  it("con más de 30 se queda con los 30 de más interacciones", () => {
    const ids = selectForYou(manyTweetsData, "edu", NOW).map((t) => t.id)
    expect(ids[0]).toBe("m34")
    expect(ids[29]).toBe("m5")
  })
})

describe("selectWhoToFollow", () => {
  it("A quién seguir: 3 como mucho, ni yo ni a quien ya sigo", () => {
    const list = selectWhoToFollow(data, "edu")
    expect(list.length).toBeLessThanOrEqual(3)
    expect(list.some((u) => u.username === "edu" || isFollowingIn(data, "edu", u.username))).toBe(false)
  })
  it("primero los que más seguidores tienen", () =>
    expect(selectWhoToFollow(data, "edu").map((u) => u.username)).toEqual(["marta", "ana"]))
  it("con muchos candidatos corta en 3", () => {
    const crowded: MockData = { ...data, users: [...data.users, user("x1", 1), user("x2", 2), user("x3", 3)] }
    expect(selectWhoToFollow(crowded, "edu").map((u) => u.username)).toEqual(["marta", "ana", "x3"])
  })
})

describe("selectUserTweets", () => {
  it("tweets de un usuario: los suyos y sus retweets, sin respuestas", () => {
    // edu: t2 (suyo), t3 (retweet) y la respuesta t6, que no cuenta.
    expect(labels(selectUserTweets(data, "edu", "edu"))).toEqual(["retweet:t3", "tweet:t2"])
  })
  it("el retweet lleva a quién lo retuiteó", () => {
    const first = selectUserTweets(data, "juanpi", "edu")[0]
    expect(first.kind === "retweet" && first.by.username).toBe("juanpi")
  })
  it("el nombre de usuario no distingue mayúsculas (/u/JUANPI)", () =>
    expect(labels(selectUserTweets(data, "JUANPI", "edu"))).toEqual(["retweet:t2", "tweet:t1"]))
  it("un usuario que no existe da lista vacía", () => expect(selectUserTweets(data, "nadie", "edu")).toEqual([]))
})

describe("selectUserLikes", () => {
  it("me gusta de un usuario: los tweets que ha marcado, el más nuevo primero", () =>
    expect(selectUserLikes(data, "edu", "edu").map((t) => t.id)).toEqual(["t1", "t3"]))
  it("solo los de ese usuario", () => expect(selectUserLikes(data, "ana", "edu").map((t) => t.id)).toEqual(["t2"]))
  it("no distingue mayúsculas y un usuario inexistente da lista vacía", () => {
    expect(selectUserLikes(data, "EDU", "edu")).toHaveLength(2)
    expect(selectUserLikes(data, "nadie", "edu")).toEqual([])
  })
})
