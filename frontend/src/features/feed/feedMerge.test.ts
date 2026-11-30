import { describe, it, expect } from "vitest"
import { getCurrentUser, getFollowingFeed } from "../../mocks"
import type { Tweet } from "../../types"
import { createSessionTweet } from "../tweets/composerRules"
import { mergeSessionTweets } from "./feedMerge"

const NOW = Date.parse("2026-11-30T12:00:00.000Z")
const edu = getCurrentUser()
const feed = getFollowingFeed()

function sessionTweet(n: number, replyToId?: string): Tweet {
  return createSessionTweet({ id: `session-${n}`, text: `hola ${n}`, author: edu, now: NOW + n * 1000, replyToId })
}

describe("mergeSessionTweets", () => {
  it("los de la sesión van delante, del más nuevo al más viejo", () => {
    const nuevo1 = sessionTweet(1)
    const nuevo2 = sessionTweet(2)
    // La sesión guarda el más nuevo primero, y así tienen que quedar en la lista
    const merged = mergeSessionTweets(feed, [nuevo2, nuevo1])
    expect(merged.slice(0, 2).map((i) => i.tweet.id)).toEqual([nuevo2.id, nuevo1.id])
    expect(merged).toHaveLength(feed.length + 2)
  })
  it("pone el tweet de la sesión como tweet normal, con su fecha", () => {
    const nuevo = sessionTweet(1)
    expect(mergeSessionTweets(feed, [nuevo])[0]).toEqual({ kind: "tweet", tweet: nuevo, at: nuevo.createdAt })
  })
  it("no toca el resto de la lista", () => {
    const merged = mergeSessionTweets(feed, [sessionTweet(1)])
    expect(merged.slice(1)).toEqual(feed)
  })
  it("las respuestas de la sesión no entran en las listas", () =>
    expect(mergeSessionTweets(feed, [sessionTweet(1, "t1")])).toEqual(feed))
  it("sin tweets de la sesión, la lista queda igual", () => expect(mergeSessionTweets(feed, [])).toEqual(feed))
})
