import { describe, it, expect } from "vitest"
import { getCurrentUser } from "../../mocks"
import { canPublish, createSessionTweet, tweetLength } from "./composerRules"

// "Ahora" fijo: así el test no depende del reloj real.
const NOW = Date.parse("2026-11-30T12:00:00.000Z")
const edu = getCurrentUser()

describe("canPublish", () => {
  it("vacío o solo espacios no se publica", () => {
    expect(canPublish("")).toBe(false)
    expect(canPublish("   \n ")).toBe(false)
  })
  it("280 sí, 281 no", () => {
    expect(canPublish("a".repeat(280))).toBe(true)
    expect(canPublish("a".repeat(281))).toBe(false)
  })
  it("un emoji cuenta como 1", () => {
    expect(tweetLength("🎉")).toBe(1)
    expect(canPublish("a".repeat(279) + "🎉")).toBe(true)
    expect(canPublish("a".repeat(280) + "🎉")).toBe(false)
  })
  it("los espacios de los extremos no cuentan, porque al publicar se recortan", () => {
    expect(tweetLength("  hola \n")).toBe(4)
    expect(canPublish("a".repeat(280) + "   ")).toBe(true)
  })
})

describe("createSessionTweet", () => {
  it("crea un tweet limpio", () => {
    const t = createSessionTweet({ id: "session-1", text: "  hola  ", author: edu, now: NOW })
    expect(t).toMatchObject({
      id: "session-1",
      text: "hola",
      author: edu,
      likeCount: 0,
      replyCount: 0,
      retweetCount: 0,
      likedByMe: false,
      retweetedByMe: false,
      interactionsLastHour: 0,
      createdAt: new Date(NOW).toISOString(),
    })
    expect(t.replyToId).toBeUndefined()
  })
  it("una respuesta guarda a qué tweet responde", () => {
    const t = createSessionTweet({ id: "session-2", text: "ok", author: edu, now: NOW, replyToId: "t1" })
    expect(t.replyToId).toBe("t1")
  })
})
