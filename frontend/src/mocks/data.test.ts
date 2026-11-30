import { describe, it, expect } from "vitest"
import { data } from "./data"
import {
  CURRENT_USERNAME,
  getCurrentUser,
  getForYouTweets,
  getReplies,
  getTweet,
  getUser,
  getUserLikes,
  getUserTweets,
  getWhoToFollow,
  isFollowing,
} from "./index"

// Estos tests vigilan los datos REALES de la app (data.ts), no las consultas:
// si alguien añade un tweet con un autor mal escrito o contadores imposibles,
// fallan aquí en vez de verse raro en pantalla.

const HOUR = 3600_000

describe("volumen de los datos falsos", () => {
  it("hay volumen suficiente", () => {
    expect(data.users.length).toBeGreaterThanOrEqual(15)
    expect(data.tweets.length).toBeGreaterThanOrEqual(40)
    expect(data.tweets.filter((t) => t.imageUrl).length).toBeGreaterThanOrEqual(3)
    expect(data.tweets.filter((t) => t.replyToId).length).toBeGreaterThanOrEqual(5)
    expect(data.retweets.length).toBeGreaterThanOrEqual(5)
  })
  it("hay tweets sin ninguna interacción y otros con cientos", () => {
    const totals = data.tweets.map((t) => t.likeCount + t.replyCount + t.retweetCount)
    expect(totals.filter((n) => n === 0).length).toBeGreaterThanOrEqual(2)
    expect(totals.filter((n) => n >= 100).length).toBeGreaterThanOrEqual(2)
  })
  it("algunos usuarios sin banner ni avatar y otros con", () => {
    expect(data.users.some((u) => !u.bannerUrl && !u.avatarUrl)).toBe(true)
    expect(data.users.some((u) => u.bannerUrl)).toBe(true)
    expect(data.users.some((u) => u.avatarUrl)).toBe(true)
  })
})

describe("integridad de los datos falsos", () => {
  const usernames = new Set(data.users.map((u) => u.username))
  const tweetIds = new Set(data.tweets.map((t) => t.id))

  it("todas las referencias existen", () => {
    // Se compara con [] (y no con un booleano) para que el fallo diga cuáles sobran.
    expect(data.tweets.filter((t) => !usernames.has(t.author))).toEqual([])
    expect(data.tweets.filter((t) => t.replyToId && !tweetIds.has(t.replyToId))).toEqual([])
    expect(data.likes.filter((l) => !usernames.has(l.username) || !tweetIds.has(l.tweetId))).toEqual([])
    expect(data.retweets.filter((r) => !usernames.has(r.by) || !tweetIds.has(r.tweetId))).toEqual([])
    expect(data.follows.filter((f) => !usernames.has(f.follower) || !usernames.has(f.followee))).toEqual([])
  })
  it("nadie se sigue a sí mismo ni retuitea una respuesta", () => {
    expect(data.follows.filter((f) => f.follower === f.followee)).toEqual([])
    const replyIds = new Set(data.tweets.filter((t) => t.replyToId).map((t) => t.id))
    expect(data.retweets.filter((r) => replyIds.has(r.tweetId))).toEqual([])
  })
  it("ids y usernames únicos; usernames en minúsculas", () => {
    expect(new Set(data.users.map((u) => u.id)).size).toBe(data.users.length)
    expect(usernames.size).toBe(data.users.length)
    expect(tweetIds.size).toBe(data.tweets.length)
    expect(data.users.filter((u) => !/^[a-z0-9_]+$/.test(u.username))).toEqual([])
  })
  it("los contadores no contradicen las relaciones", () => {
    // Los contadores incluyen las acciones que aparecen en likes/retweets/respuestas
    // (si edu le ha dado me gusta, likeCount >= 1), y nunca son negativos.
    const bad = data.tweets.filter((t) => {
      const likes = data.likes.filter((l) => l.tweetId === t.id).length
      const retweets = data.retweets.filter((r) => r.tweetId === t.id).length
      const replies = data.tweets.filter((r) => r.replyToId === t.id).length
      const total = t.likeCount + t.replyCount + t.retweetCount
      return (
        t.likeCount < likes ||
        t.retweetCount < retweets ||
        t.replyCount < replies ||
        t.likeCount < 0 ||
        t.replyCount < 0 ||
        t.retweetCount < 0 ||
        t.interactionsLastHour < 0 ||
        t.interactionsLastHour > total // lo de la última hora es parte del total
      )
    })
    expect(bad.map((t) => t.id)).toEqual([])
  })
  it("los seguidores y seguidos de cada usuario no contradicen los follows", () => {
    const bad = data.users.filter((u) => {
      const followers = data.follows.filter((f) => f.followee === u.username).length
      const following = data.follows.filter((f) => f.follower === u.username).length
      return u.followersCount < followers || u.followingCount < following
    })
    expect(bad.map((u) => u.username)).toEqual([])
  })
  it("todas las fechas están entre hace 48 h y ahora", () => {
    // (joinedAt queda fuera: "se unió en ..." es de hace meses.)
    const now = Date.now()
    const dates = [...data.tweets.map((t) => t.createdAt), ...data.retweets.map((r) => r.at)]
    const outOfRange = dates.filter((d) => {
      const age = now - Date.parse(d)
      return Number.isNaN(age) || age < 0 || age > 48 * HOUR
    })
    expect(outOfRange).toEqual([])
  })
  it("una respuesta es posterior al tweet al que responde, y un retweet al original", () => {
    const createdAt = new Map(data.tweets.map((t) => [t.id, Date.parse(t.createdAt)]))
    // Un id que no existe lo detecta el test de referencias; aquí vale 0.
    const originalDate = (id: string) => createdAt.get(id) ?? 0
    const earlyReplies = data.tweets.filter((t) => t.replyToId && Date.parse(t.createdAt) < originalDate(t.replyToId))
    const earlyRetweets = data.retweets.filter((r) => Date.parse(r.at) < originalDate(r.tweetId))
    expect(earlyReplies.map((t) => t.id)).toEqual([])
    expect(earlyRetweets).toEqual([])
  })
})

describe("funciones de acceso (index.ts)", () => {
  it("el usuario actual es edu y existe", () => {
    expect(CURRENT_USERNAME).toBe("edu")
    expect(getCurrentUser().username).toBe("edu")
  })
  it("las rutas con mayúsculas o cosas que no existen no rompen (/u/EDU, /tweet/xyz)", () => {
    expect(getUser("EDU")?.username).toBe("edu")
    expect(getUser("nadie")).toBeUndefined()
    expect(getTweet("xyz")).toBeUndefined()
    expect(getUserTweets("nadie")).toEqual([])
    expect(getUserLikes("nadie")).toEqual([])
    expect(getReplies("xyz")).toEqual([])
  })
  it("los tweets del perfil de edu usan edu como yo", () => {
    expect(getUserTweets("EDU").length).toBeGreaterThan(0)
    expect(getUserLikes("edu").every((t) => t.likedByMe)).toBe(true)
  })
  it("isFollowing mira al usuario actual", () => {
    expect(isFollowing("juanpi")).toBe(true)
    expect(isFollowing("JUANPI")).toBe(true)
    expect(isFollowing("omar")).toBe(false)
  })
  it("Para ti tiene contenido y alguna imagen", () => {
    const list = getForYouTweets()
    expect(list.length).toBeGreaterThanOrEqual(15)
    expect(list.some((t) => t.imageUrl)).toBe(true)
  })
  it("edu sigue al menos a 5 personas y hay 3 sugerencias", () => {
    expect(data.follows.filter((f) => f.follower === "edu").length).toBeGreaterThanOrEqual(5)
    expect(getWhoToFollow()).toHaveLength(3)
  })
})
