import { describe, it, expect } from "vitest"
import type { Tweet, User } from "../../../types"
import { interactionCount } from "../../../lib/counts"
import { heatById, layoutTiles, tileSize, tileWeight, type TileRect } from "./layout"

const author: User = {
  id: "u1",
  username: "ana",
  displayName: "Ana",
  bio: "",
  campus: "Madrid",
  joinedAt: "2025-01-01T00:00:00Z",
  followersCount: 0,
  followingCount: 0,
}

// Crea un tweet con un total de interacciones. Lo reparto entre me gusta,
// respuestas y retweets; da igual cómo, solo importa que la suma sea `total`.
function makeTweet(id: string, total: number, interactionsLastHour = 0): Tweet {
  const likeCount = Math.ceil(total / 2)
  const replyCount = Math.floor(total / 4)
  return {
    id,
    author,
    text: `tweet ${id}`,
    createdAt: "2026-11-30T10:00:00Z",
    likeCount,
    replyCount,
    retweetCount: total - likeCount - replyCount,
    likedByMe: false,
    retweetedByMe: false,
    interactionsLastHour,
  }
}

// Las 18 interacciones del boceto, de más a menos. La racha de la última hora
// es una décima parte (así el más caliente es el primero, con 41).
const TOTALS = [412, 260, 198, 140, 121, 96, 74, 61, 48, 39, 31, 25, 19, 15, 11, 8, 6, 4]
const tweets: Tweet[] = TOTALS.map((total, i) => makeTweet(`t${i}`, total, Math.floor(total / 10)))

const withZero: Tweet[] = [...tweets, makeTweet("cero", 0)]
const allCold: Tweet[] = TOTALS.map((total, i) => makeTweet(`c${i}`, total, 0))

const W = 600
const H = 400

function area(r: TileRect) {
  return r.width * r.height
}

function isFinite4(r: TileRect) {
  return [r.x, r.y, r.width, r.height].every(Number.isFinite)
}

describe("tileWeight", () => {
  it("es el total de interacciones", () => {
    expect(tileWeight(makeTweet("a", 412))).toBe(412)
    expect(interactionCount(tweets[0])).toBe(412) // el fixture cuadra con el boceto
  })
  it("nunca baja de 1, para que un tweet sin interacciones se vea", () => {
    expect(tileWeight(makeTweet("a", 0))).toBe(1)
  })
})

describe("layoutTiles", () => {
  it("un rectángulo por tweet, todos dentro del área", () => {
    const rects = layoutTiles(tweets, W, H, null)
    expect(rects).toHaveLength(tweets.length)
    rects.forEach((r) => {
      expect(r.x).toBeGreaterThanOrEqual(0)
      expect(r.y).toBeGreaterThanOrEqual(0)
      expect(r.x + r.width).toBeLessThanOrEqual(W + 0.01)
      expect(r.y + r.height).toBeLessThanOrEqual(H + 0.01)
    })
  })

  it("cada rectángulo conserva el id de su tweet", () => {
    const ids = layoutTiles(tweets, W, H, null).map((r) => r.id)
    expect([...ids].sort()).toEqual(tweets.map((t) => t.id).sort())
  })

  it("el área es proporcional al peso", () => {
    const rects = layoutTiles(tweets, W, H, null)
    const totalWeight = tweets.reduce((sum, t) => sum + tileWeight(t), 0)
    tweets.forEach((t) => {
      const r = rects.find((rect) => rect.id === t.id)!
      const share = area(r) / (W * H)
      expect(Math.abs(share - tileWeight(t) / totalWeight)).toBeLessThan(0.01)
    })
  })

  it("el expandido ocupa más o menos la mitad", () => {
    const r = layoutTiles(tweets, W, H, tweets[5].id).find((r) => r.id === tweets[5].id)!
    expect(area(r) / (W * H)).toBeCloseTo(0.5, 1)
  })

  it("los demás se reparten la otra mitad según su peso", () => {
    const rects = layoutTiles(tweets, W, H, tweets[5].id)
    const first = rects.find((r) => r.id === tweets[0].id)!
    const second = rects.find((r) => r.id === tweets[1].id)!
    expect(area(first) / area(second)).toBeCloseTo(412 / 260)
  })

  it("si el expandido pesa más que todos los demás juntos, no se encoge", () => {
    const pair = [makeTweet("grande", 412), makeTweet("pequeño", 4)]
    const r = layoutTiles(pair, W, H, "grande").find((r) => r.id === "grande")!
    expect(area(r) / (W * H)).toBeGreaterThan(0.5)
  })

  it("un solo tweet expandido llena el área", () => {
    const [r] = layoutTiles([tweets[0]], W, H, tweets[0].id)
    expect(area(r)).toBeCloseTo(W * H)
  })

  it("un id expandido que no está en la lista se ignora", () => {
    expect(layoutTiles(tweets, W, H, "no-existe")).toEqual(layoutTiles(tweets, W, H, null))
  })

  it("un tweet con 0 interacciones sigue siendo visible", () => {
    const r = layoutTiles(withZero, W, H, null).find((r) => r.id === "cero")!
    expect(area(r)).toBeGreaterThan(0)
    expect(r.width).toBeGreaterThan(0)
    expect(r.height).toBeGreaterThan(0)
  })

  it("contenedor sin medir o lista vacía → []", () => {
    expect(layoutTiles(tweets, 0, H, null)).toEqual([])
    expect(layoutTiles(tweets, W, 0, null)).toEqual([])
    expect(layoutTiles([], W, H, null)).toEqual([])
    expect(layoutTiles([], W, H, "lo-que-sea")).toEqual([])
  })

  it("ningún NaN", () => {
    const cases = [
      layoutTiles(tweets, W, H, null),
      layoutTiles(tweets, W, H, tweets[5].id),
      layoutTiles([tweets[0]], W, H, tweets[0].id),
      layoutTiles(withZero, W, H, null),
      layoutTiles(withZero, W, H, "cero"),
      layoutTiles(allCold, W, H, null),
    ]
    cases.forEach((rects) => {
      expect(rects.length).toBeGreaterThan(0)
      expect(rects.every(isFinite4)).toBe(true)
    })
  })
})

describe("heatById", () => {
  it("racha: el máximo vale 1 y el resto es proporcional", () => {
    const heat = heatById(tweets)
    expect(Math.max(...heat.values())).toBe(1)
    expect(heat.get("t0")).toBe(1)
    expect(heat.get("t1")).toBeCloseTo(26 / 41)
  })

  it("racha: si nadie tiene interacciones en la última hora, todo vale 0 (no NaN)", () => {
    expect([...heatById(allCold).values()].every((h) => h === 0)).toBe(true)
  })

  it("racha: una lista vacía da un mapa vacío", () => {
    expect(heatById([]).size).toBe(0)
  })
})

describe("tileSize", () => {
  it("tamaños de rectángulo", () => {
    expect(tileSize({ id: "a", x: 0, y: 0, width: 200, height: 120 })).toBe("large")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 100, height: 60 })).toBe("medium")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 60, height: 40 })).toBe("small")
  })

  it("hacen falta ancho y alto: uno solo grande no basta", () => {
    expect(tileSize({ id: "a", x: 0, y: 0, width: 300, height: 60 })).toBe("medium")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 300, height: 40 })).toBe("small")
  })

  it("los límites exactos caen en el tamaño de abajo", () => {
    expect(tileSize({ id: "a", x: 0, y: 0, width: 140, height: 90 })).toBe("medium")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 70, height: 45 })).toBe("small")
  })

  it("diminuto: no cabe ni una línea de 13 px con su número entero", () => {
    expect(tileSize({ id: "a", x: 0, y: 0, width: 23, height: 12 })).toBe("tiny")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 8, height: 300 })).toBe("tiny")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 300, height: 8 })).toBe("tiny")
  })

  it("diminuto: basta con que falte ancho o alto, no hacen falta los dos", () => {
    expect(tileSize({ id: "a", x: 0, y: 0, width: 27, height: 100 })).toBe("tiny")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 100, height: 19 })).toBe("tiny")
  })

  it("diminuto: el límite exacto (28 de ancho, 20 de alto) ya es pequeño", () => {
    // Aquí el límite va al revés que arriba: se es diminuto por estar por
    // debajo (< 28, < 20), así que 28 y 20 justos todavía caben.
    expect(tileSize({ id: "a", x: 0, y: 0, width: 28, height: 20 })).toBe("small")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 27.9, height: 20 })).toBe("tiny")
    expect(tileSize({ id: "a", x: 0, y: 0, width: 28, height: 19.9 })).toBe("tiny")
  })
})
