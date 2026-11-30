import { describe, it, expect } from "vitest"
import i18n from "./index"

describe("i18n", () => {
  it("traduce al español", () => {
    expect(i18n.t("nav.home")).toBe("Inicio")
  })
  it("usa plurales", () => {
    expect(i18n.t("tweet.replies", { count: 1 })).toBe("1 respuesta")
    expect(i18n.t("tweet.replies", { count: 3 })).toBe("3 respuestas")
  })
  it("pone el número en el nombre de los botones de un tweet, también con 0 y 1", () => {
    // Sin formas _one/_other, i18next usa la clave base para cualquier número
    expect(i18n.t("tweet.likeLabel", { count: 13 })).toBe("Me gusta: 13")
    expect(i18n.t("tweet.retweetLabel", { count: 1 })).toBe("Retweets: 1")
    expect(i18n.t("tweet.replyLabel", { count: 0 })).toBe("Respuestas: 0")
  })
  it("interpola nombres", () => {
    expect(i18n.t("tweet.retweetedBy", { name: "Juan Pablo" })).toBe("Juan Pablo lo retuiteó")
  })
})
