import { describe, it, expect } from "vitest"
import { countWithMine, interactionCount } from "./counts"

describe("counts", () => {
  it("sumo el mío si antes no estaba", () => expect(countWithMine(5, false, true)).toBe(6))
  it("no lo cuento dos veces si ya venía marcado", () => expect(countWithMine(5, true, true)).toBe(5))
  it("lo resto al desmarcar", () => expect(countWithMine(5, true, false)).toBe(4))
  it("nunca baja de 0 con datos incoherentes", () => expect(countWithMine(0, true, false)).toBe(0))
  it("datos incoherentes y marcado = 1", () => expect(countWithMine(0, true, true)).toBe(1))
  it("interacciones = me gusta + respuestas + retweets", () =>
    expect(interactionCount({ likeCount: 3, replyCount: 2, retweetCount: 1 })).toBe(6))
})
