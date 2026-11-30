# Frontend: estructura de la app — Plan de implementación

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Montar el esqueleto navegable del Twitter de 42 (menú lateral, Inicio con «Para ti» en forma de mapa y «Siguiendo» en lista, perfil y página de tweet) funcionando con datos falsos.

**Architecture:** SPA de React con una ruta de layout de React Router que pinta el menú y la columna derecha una vez y cambia el centro con `<Outlet />`. Los datos falsos viven en `src/mocks/`: datos crudos + consultas puras + funciones de acceso con nombre claro que los componentes importan directamente (enfoque A del diseño). El mapa de «Para ti» calcula posiciones con `d3-hierarchy` en una función pura y React pinta `div` absolutos animados con transiciones CSS.

**Tech Stack:** React 19.3, TypeScript 7, Vite 8, `react-router` 8.5.1, `d3-hierarchy` 3, `i18next` 27 + `react-i18next` 18, Vitest 5, CSS Modules.

**Spec:** `docs/superpowers/specs/2026-11-30-frontend-estructura-design.md`

## Global Constraints

- Todos los comandos se ejecutan dentro de `frontend/`. Rama: `frontend/structure`.
- Dependencias nuevas permitidas, y ninguna otra sin consultar: `d3-hierarchy`, `@types/d3-hierarchy`, `i18next`, `react-i18next`, `vitest`. No usar `@tanstack/react-query` ni `zustand` (siguen instalados, sin usar).
- Sin recursos externos: nada de URLs a CDNs, fuentes o imágenes de internet. Las imágenes de prueba son SVG pequeños en `frontend/public/mock/`.
- Todo texto visible pasa por `t("...")` con las claves de `src/i18n/es.json` (Tarea 1). Si hace falta un texto nuevo, se añade su clave a `es.json`.
- Estilos con CSS Modules (`X.module.css` junto a su componente). Los colores, espacios, radios, tamaños de letra, `z-index` y anchos salen de las variables de `src/styles/tokens.css`; ningún color en hexadecimal fuera de ese archivo (los SVG de `public/mock/` aparte).
- Usuario actual fijo: `CURRENT_USERNAME = "edu"` (de `src/mocks/index.ts`).
- No tocar `nginx.conf`, el proxy de `vite.config.ts` ni nada de `backend/`.
- Código legible para alguien que empieza con React: componentes pequeños, nada de abstracciones «por si acaso», y comentarios en español que expliquen el *porqué* cuando no sea obvio (como los del `Tweet.tsx` actual).
- Al acabar cada tarea pasan `npm run build`, `npm run lint` y `npm test`, y se hace **un commit** con mensaje convencional (`feat(frontend): …`, `chore(frontend): …`, `test(frontend): …`) terminado en la línea `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. **Mapa con entradas degeneradas:** contenedor de 0 px en el primer render, lista vacía, un solo tweet expandido, tweets con 0 interacciones y todos con racha 0. Lo esperado: ningún `NaN`, ningún rectángulo invisible y un estado vacío legible. → Tarea 4, tests `layoutTiles`/`heatById`.
2. **Navegar de un perfil a otro (o de un tweet a otro) sin pasar por otra página:** el estado del anterior (pestaña activa, Seguir, me gusta) no debe arrastrarse. → Tareas 10 y 11, `key` en el elemento de ruta + comprobación manual.
3. **Contadores que se duplican o quedan negativos** al alternar me gusta/retweet/seguir sobre algo que ya venía marcado, o con datos falsos incoherentes. → Tarea 2 (`countWithMine`) y Tarea 3 (tests de integridad).
4. **Compositor con solo espacios o con emojis cerca del límite de 280:** no se publica texto vacío y un emoji cuenta como 1. → Tarea 8, tests de `canPublish`.
5. **Rutas a cosas que no existen o con mayúsculas** (`/u/EDU`, `/tweet/xyz`, un tweet publicado en la sesión abierto en su página): se encuentra lo que existe y lo que no muestra el mensaje de «no existe» sin romperse. → Tarea 3 (`findUser` sin distinguir mayúsculas) y Tarea 11 (búsqueda también en los tweets de la sesión).

---

## Mapa de archivos

```
frontend/
  package.json                         Tarea 1 (deps + script "test")
  public/mock/*.svg                    Tarea 3 (portadas e imágenes de tweets)
  src/
    main.tsx                           Tarea 1 (i18n) · Tarea 6 (RouterProvider)
    index.css                          Tarea 1 (reset + base, importa tokens)
    styles/tokens.css                  Tarea 1
    i18n/index.ts, es.json, i18n.test.ts            Tarea 1
    types.ts                           Tarea 2
    lib/time.ts, time.test.ts          Tarea 2
    lib/counts.ts, counts.test.ts      Tarea 2
    mocks/queries.ts, queries.test.ts  Tarea 3 (consultas puras sobre MockData)
    mocks/data.ts                      Tarea 3 (datos crudos)
    mocks/index.ts, data.test.ts       Tarea 3 (funciones de acceso + integridad)
    features/feed/forYouMap/layout.ts, layout.test.ts   Tarea 4
    components/avatar.ts, avatar.test.ts, Avatar.tsx, Button.tsx, Tabs.tsx,
      Modal.tsx, ComingSoon.tsx, EmptyState.tsx (+ .module.css)   Tarea 5
    app/router.tsx, Layout.tsx, NotFoundPage.tsx, ComingSoonPage.tsx   Tarea 6
    app/sessionTweetsContext.ts, SessionTweetsProvider.tsx             Tarea 6
    layout/Sidebar.tsx, RightColumn.tsx (+ .module.css)                Tarea 6
    features/tweets/TweetCard.tsx, TweetActions.tsx (+ .module.css)    Tarea 7
    features/tweets/composer.ts, composer.test.ts, Composer.tsx       Tarea 8
    features/feed/feedMerge.ts, feedMerge.test.ts, HomePage.tsx, FollowingList.tsx   Tarea 8
    features/feed/forYouMap/ForYouMap.tsx (+ .module.css)              Tarea 9
    features/profile/ProfilePage.tsx, ProfileHeader.tsx (+ .module.css) Tarea 10
    features/tweets/TweetPage.tsx (+ .module.css)                      Tarea 11
  Se borran: src/App.tsx, src/App.css (Tarea 6), src/components/Tweet.tsx (Tarea 7),
             src/assets/hero.png, react.svg, vite.svg (Tarea 1)
```

---

### Tarea 1: Base del proyecto (dependencias, Vitest, tokens, i18n)

**Files:**
- Modify: `frontend/package.json`, `frontend/src/index.css`, `frontend/src/main.tsx`
- Create: `frontend/src/styles/tokens.css`, `frontend/src/i18n/index.ts`, `frontend/src/i18n/es.json`, `frontend/src/i18n/i18n.test.ts`
- Delete: `frontend/src/assets/hero.png`, `frontend/src/assets/react.svg`, `frontend/src/assets/vite.svg`

**Interfaces:**
- Produces: `src/i18n/index.ts` exporta por defecto la instancia `i18n` ya inicializada (`lng: "es"`, `resources: { es: { translation: es } }`, `interpolation: { escapeValue: false }`, usando `initReactI18next`) y `export const LOCALE = "es"`. Los componentes usan `const { t } = useTranslation()`. Las claves de `es.json` de abajo son las que usan las tareas siguientes.
- Produces: variables en `tokens.css` (nombres fijos, valores a elección): `--color-bg`, `--color-surface`, `--color-surface-hover`, `--color-border`, `--color-text`, `--color-text-muted`, `--color-accent`, `--color-accent-contrast`, `--color-like`, `--color-retweet`, `--color-heat-cold` (gris azulado, ≈ `#56657a`), `--color-heat-hot` (azul vivo, ≈ `#1d9bf0`), `--space-1`…`--space-6`, `--radius-sm`, `--radius-md`, `--radius-full`, `--font-size-sm`, `--font-size-md`, `--font-size-lg`, `--font-size-xl`, `--z-sidebar`, `--z-modal`, `--sidebar-collapsed` (72px), `--sidebar-expanded` (240px), `--right-column` (320px), `--center-max` (760px), `--shadow-overlay`.

- [ ] **Step 1: Instalar dependencias y añadir el script de tests**

Run: `npm install d3-hierarchy i18next react-i18next && npm install -D @types/d3-hierarchy vitest`
Añadir a `package.json` → `"scripts"`: `"test": "vitest run"`.

- [ ] **Step 2: Escribir el test de i18n que falla** (`src/i18n/i18n.test.ts`)

```ts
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
  it("interpola nombres", () => {
    expect(i18n.t("tweet.retweetedBy", { name: "Juan Pablo" })).toBe("Juan Pablo lo retuiteó")
  })
})
```

- [ ] **Step 3: Ejecutarlo y ver que falla**

Run: `npm test`
Expected: FAIL (no existe `./index`).

- [ ] **Step 4: Crear `src/i18n/es.json` con este contenido exacto y `src/i18n/index.ts`**

```json
{
  "nav": { "mainMenu": "Menú principal", "home": "Inicio", "search": "Buscar", "chat": "Chat", "canvas": "Lienzo", "profile": "Perfil", "settings": "Ajustes", "compose": "Publicar un tweet", "myProfile": "Tu perfil" },
  "search": { "placeholder": "Buscar", "label": "Buscar en 42", "youSearched": "Has buscado «{{q}}»" },
  "comingSoon": { "title": "Próximamente", "body": "{{section}} todavía no está lista. ¡Estamos en ello!" },
  "notFound": { "title": "Esta página no existe", "backHome": "Volver a Inicio" },
  "common": { "back": "Volver", "close": "Cerrar" },
  "time": { "now": "ahora" },
  "home": { "forYou": "Para ti", "following": "Siguiendo", "period": "últimas 24 h" },
  "composer": {
    "placeholder": "¿Qué está pasando?",
    "replyPlaceholder": "Escribe tu respuesta",
    "publish": "Publicar",
    "reply": "Responder",
    "addImage": "Añadir imagen (próximamente)",
    "remaining_one": "Te queda {{count}} carácter",
    "remaining_other": "Te quedan {{count}} caracteres"
  },
  "tweet": {
    "title": "Tweet",
    "retweetedBy": "{{name}} lo retuiteó",
    "replies_one": "{{count}} respuesta",
    "replies_other": "{{count}} respuestas",
    "viewReplies_one": "Ver la respuesta →",
    "viewReplies_other": "Ver las {{count}} respuestas →",
    "like": "Me gusta",
    "unlike": "Quitar me gusta",
    "retweet": "Retuitear",
    "undoRetweet": "Deshacer retweet",
    "reply": "Responder",
    "notFound": "Este tweet no existe",
    "noReplies": "Todavía no hay respuestas"
  },
  "map": {
    "legendCold": "Tranquilo",
    "legendHot": "En racha (muchas interacciones en la última hora)",
    "interactions_one": "{{count}} interacción",
    "interactions_other": "{{count}} interacciones",
    "tileLabel": "@{{username}}: {{text}} · {{interactions}}",
    "empty": "Nadie ha tuiteado en las últimas 24 horas. ¡Sé el primero!"
  },
  "following": { "empty": "Todavía no hay tweets de la gente a la que sigues." },
  "profile": {
    "tweetCount_one": "{{count}} tweet",
    "tweetCount_other": "{{count}} tweets",
    "follow": "Seguir",
    "following": "Siguiendo",
    "message": "Mensaje",
    "editProfile": "Editar perfil",
    "joined": "Se unió en {{date}}",
    "followingLabel": "siguiendo",
    "followersLabel_one": "seguidor",
    "followersLabel_other": "seguidores",
    "tabTweets": "Tweets",
    "tabLikes": "Me gusta",
    "notFound": "Este usuario no existe",
    "noTweets": "Todavía no ha tuiteado.",
    "noLikes": "Todavía no le ha dado me gusta a nada."
  },
  "whoToFollow": { "title": "A quién seguir" },
  "canvasBox": { "title": "Lienzo en vivo", "soon": "Próximamente" }
}
```

- [ ] **Step 5: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS (3 tests).

- [ ] **Step 6: Tokens, CSS base y limpieza de la plantilla**

Crear `src/styles/tokens.css` con las variables de **Interfaces** (tema claro). Sustituir `src/index.css` por: `@import "./styles/tokens.css";`, un reset mínimo (`box-sizing: border-box`, márgenes a 0, `font-family: system-ui, sans-serif`), `body { background: var(--color-bg); color: var(--color-text); }` y `@media (prefers-reduced-motion: reduce) { *, *::before, *::after { transition: none !important; animation: none !important; } }`. Borrar los tres archivos de `src/assets/`. Añadir `import "./i18n"` en `main.tsx` antes de `App`.

- [ ] **Step 7: Verificar y commit**

Run: `npm run build && npm run lint && npm test`
Expected: los tres sin errores.

```bash
git add -A frontend
git commit -m "chore(frontend): add i18n, vitest, design tokens and clean Vite template"
```

---

### Tarea 2: Tipos y utilidades compartidas (fechas y contadores)

**Files:**
- Create: `frontend/src/types.ts`, `frontend/src/lib/time.ts`, `frontend/src/lib/time.test.ts`, `frontend/src/lib/counts.ts`, `frontend/src/lib/counts.test.ts`

**Interfaces:**
- Consumes: `i18n` y `LOCALE` de `src/i18n/index.ts`.
- Produces (`src/types.ts`):

```ts
export type User = {
  id: string
  username: string          // sin @, en minúsculas
  displayName: string
  avatarUrl?: string
  bannerUrl?: string
  bio: string
  campus: string
  joinedAt: string          // ISO 8601
  followersCount: number
  followingCount: number
}

export type Tweet = {
  id: string
  author: User
  text: string
  imageUrl?: string
  createdAt: string         // ISO 8601
  likeCount: number
  replyCount: number
  retweetCount: number
  likedByMe: boolean
  retweetedByMe: boolean
  replyToId?: string
  interactionsLastHour: number
}

// Un elemento de una lista: o un tweet, o un retweet (quién lo retuiteó + el original).
// `at` es la fecha por la que se ordena: la del tweet, o la del retweet.
export type FeedItem =
  | { kind: "tweet"; tweet: Tweet; at: string }
  | { kind: "retweet"; by: User; tweet: Tweet; at: string }
```

- Produces (`src/lib/time.ts`): `formatTimeAgo(iso: string, now?: number): string`, `formatJoinedDate(iso: string): string`, `formatFullDate(iso: string): string`.
- Produces (`src/lib/counts.ts`): `countWithMine(initialCount: number, initiallyMine: boolean, mineNow: boolean): number` y `interactionCount(t: Pick<Tweet, "likeCount" | "replyCount" | "retweetCount">): number`.

- [ ] **Step 1: Escribir los tests que fallan**

`src/lib/time.test.ts`:

```ts
const NOW = new Date(2026, 10, 30, 18, 0).getTime()
const ago = (ms: number) => new Date(NOW - ms).toISOString()
const MIN = 60_000, HOUR = 60 * MIN, DAY = 24 * HOUR

it("menos de un minuto es «ahora»", () => expect(formatTimeAgo(ago(30_000), NOW)).toBe("ahora"))
it("una fecha futura es «ahora»", () => expect(formatTimeAgo(ago(-10_000), NOW)).toBe("ahora"))
it("minutos", () => expect(formatTimeAgo(ago(5 * MIN), NOW)).toBe("hace 5 min"))
it("horas", () => expect(formatTimeAgo(ago(2 * HOUR + 10 * MIN), NOW)).toBe("hace 2 h"))
it("días", () => expect(formatTimeAgo(ago(3 * DAY), NOW)).toBe("hace 3 d"))
it("fecha de alta", () => expect(formatJoinedDate(new Date(2026, 10, 12).toISOString())).toBe("noviembre de 2026"))
it("fecha completa", () => expect(formatFullDate(new Date(2026, 10, 30, 16, 42).toISOString())).toBe("16:42 · 30 nov 2026"))
```

`src/lib/counts.test.ts`:

```ts
it("sumo el mío si antes no estaba", () => expect(countWithMine(5, false, true)).toBe(6))
it("no lo cuento dos veces si ya venía marcado", () => expect(countWithMine(5, true, true)).toBe(5))
it("lo resto al desmarcar", () => expect(countWithMine(5, true, false)).toBe(4))
it("nunca baja de 0 con datos incoherentes", () => expect(countWithMine(0, true, false)).toBe(0))
it("datos incoherentes y marcado = 1", () => expect(countWithMine(0, true, true)).toBe(1))
it("interacciones = me gusta + respuestas + retweets", () =>
  expect(interactionCount({ likeCount: 3, replyCount: 2, retweetCount: 1 })).toBe(6))
```

- [ ] **Step 2: Ejecutarlos y ver que fallan**

Run: `npm test`
Expected: FAIL (funciones no definidas).

- [ ] **Step 3: Implementar `types.ts`, `time.ts` y `counts.ts`**

`formatTimeAgo`: si faltan menos de 60 s o la fecha es futura → `i18n.t("time.now")`. Si no, la mayor unidad entera entre minutos (< 60 min), horas (< 24 h) y días, con `new Intl.RelativeTimeFormat(LOCALE, { style: "short", numeric: "always" }).format(-n, unidad)`. `formatJoinedDate`: `Intl.DateTimeFormat(LOCALE, { month: "long", year: "numeric" })`. `formatFullDate`: hora `{ hour: "2-digit", minute: "2-digit" }` + `" · "` + fecha `{ day: "numeric", month: "short", year: "numeric" }`. `countWithMine` = `max(0, initialCount - (initiallyMine ? 1 : 0)) + (mineNow ? 1 : 0)`.

- [ ] **Step 4: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS.

- [ ] **Step 5: Verificar y commit**

Run: `npm run build && npm run lint && npm test` (todo sin errores)

```bash
git add frontend/src/types.ts frontend/src/lib
git commit -m "feat(frontend): add shared types and date/count helpers"
```

---

### Tarea 3: Datos falsos y consultas

**Files:**
- Create: `frontend/src/mocks/queries.ts`, `frontend/src/mocks/queries.test.ts`, `frontend/src/mocks/data.ts`, `frontend/src/mocks/index.ts`, `frontend/src/mocks/data.test.ts`, `frontend/public/mock/*.svg`

**Interfaces:**
- Consumes: `User`, `Tweet`, `FeedItem` (Tarea 2), `interactionCount` (Tarea 2).
- Produces (`src/mocks/queries.ts`), consultas **puras** que reciben los datos (así se prueban con datos pequeños):

```ts
export type MockTweet = Omit<Tweet, "author" | "likedByMe" | "retweetedByMe"> & { author: string } // username
export type MockData = {
  users: User[]
  tweets: MockTweet[]
  follows: { follower: string; followee: string }[]
  likes: { username: string; tweetId: string }[]
  retweets: { by: string; tweetId: string; at: string }[]
}

export function findUser(data: MockData, username: string): User | undefined   // sin distinguir mayúsculas
export function isFollowingIn(data: MockData, follower: string, followee: string): boolean
export function selectTweet(data: MockData, id: string, me: string): Tweet | undefined
export function selectReplies(data: MockData, tweetId: string, me: string): Tweet[]        // más antigua primero
export function selectFollowingFeed(data: MockData, me: string): FeedItem[]                // más nuevo primero
export function selectForYou(data: MockData, me: string, now: number): Tweet[]
export function selectUserTweets(data: MockData, username: string, me: string): FeedItem[] // más nuevo primero
export function selectUserLikes(data: MockData, username: string, me: string): Tweet[]     // más nuevo primero
export function selectWhoToFollow(data: MockData, me: string): User[]
```

`likedByMe` / `retweetedByMe` se calculan con `likes` / `retweets` de `me`. `FeedItem.at` es `createdAt` (tweet) o `at` (retweet).

- Produces (`src/mocks/index.ts`), lo que usan los componentes (ya enlazado a los datos de `data.ts` y a `CURRENT_USERNAME`):

```ts
export const CURRENT_USERNAME = "edu"
export function getCurrentUser(): User
export function getUser(username: string): User | undefined
export function getTweet(id: string): Tweet | undefined
export function getReplies(tweetId: string): Tweet[]
export function getFollowingFeed(): FeedItem[]
export function getForYouTweets(now?: number): Tweet[]
export function getUserTweets(username: string): FeedItem[]
export function getUserLikes(username: string): Tweet[]
export function getWhoToFollow(): User[]
export function isFollowing(username: string): boolean   // ¿lo sigue el usuario actual?
```

- [ ] **Step 1: Escribir los tests de las consultas** (`src/mocks/queries.test.ts`)

Con un `MockData` pequeño hecho en el propio test (3–4 usuarios, unos 6 tweets con una respuesta, un retweet, un like y un follow), y `NOW` fijo:

```ts
it("findUser no distingue mayúsculas", () => expect(findUser(data, "EDU")?.username).toBe("edu"))
it("findUser devuelve undefined si no existe", () => expect(findUser(data, "nadie")).toBeUndefined())
it("likedByMe y retweetedByMe salen de me", () => {
  expect(selectTweet(data, "t1", "edu")?.likedByMe).toBe(true)
  expect(selectTweet(data, "t1", "ana")?.likedByMe).toBe(false)
})
it("Siguiendo: gente seguida + yo, sin respuestas, con retweets, más nuevo primero", () => {
  const items = selectFollowingFeed(data, "edu")
  expect(items.some(i => i.tweet.replyToId)).toBe(false)
  expect(items.some(i => i.kind === "retweet")).toBe(true)
  expect(items.every(i => ["edu", "juanpi"].includes(i.kind === "retweet" ? i.by.username : i.tweet.author.username))).toBe(true)
  expect(items.map(i => i.at)).toEqual([...items.map(i => i.at)].sort().reverse())
})
it("Para ti: solo últimas 24 h, sin respuestas, ordenado por interacciones, máximo 30", () => {
  const list = selectForYou(data, "edu", NOW)
  expect(list.every(t => NOW - Date.parse(t.createdAt) <= 24 * 3600_000)).toBe(true)
  expect(list.some(t => t.replyToId)).toBe(false)
  expect(list.map(interactionCount)).toEqual([...list.map(interactionCount)].sort((a, b) => b - a))
  expect(selectForYou(manyTweetsData, "edu", NOW)).toHaveLength(30)   // fixture con 35 tweets recientes
})
it("respuestas: de la más antigua a la más nueva", () =>
  expect(selectReplies(data, "t1", "edu").map(t => t.id)).toEqual(["r1", "r2"]))
it("A quién seguir: 3 como mucho, ni yo ni a quien ya sigo", () => {
  const list = selectWhoToFollow(data, "edu")
  expect(list.length).toBeLessThanOrEqual(3)
  expect(list.some(u => u.username === "edu" || isFollowingIn(data, "edu", u.username))).toBe(false)
})
it("tweets de un usuario: los suyos y sus retweets, sin respuestas", () => { /* ... */ })
it("me gusta de un usuario: los tweets que ha marcado", () => { /* ... */ })
```

(Los dos últimos con aserciones concretas sobre los ids del fixture.)

- [ ] **Step 2: Ejecutarlos y ver que fallan**

Run: `npm test`
Expected: FAIL.

- [ ] **Step 3: Implementar `queries.ts`**

- [ ] **Step 4: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS.

- [ ] **Step 5: Escribir el test de integridad de los datos reales** (`src/mocks/data.test.ts`)

```ts
it("hay volumen suficiente", () => {
  expect(data.users.length).toBeGreaterThanOrEqual(15)
  expect(data.tweets.length).toBeGreaterThanOrEqual(40)
  expect(data.tweets.filter(t => t.imageUrl).length).toBeGreaterThanOrEqual(3)
  expect(data.tweets.filter(t => t.replyToId).length).toBeGreaterThanOrEqual(5)
  expect(data.retweets.length).toBeGreaterThanOrEqual(5)
})
it("todas las referencias existen", () => { /* autores, replyToId, likes, retweets y follows apuntan a usuarios/tweets que existen */ })
it("ids y usernames únicos; usernames en minúsculas", () => { /* ... */ })
it("los contadores no contradicen las relaciones", () => {
  // si edu le ha dado me gusta → likeCount ≥ 1; si lo ha retuiteado → retweetCount ≥ 1;
  // replyCount ≥ número de respuestas que existen en los datos
})
it("todas las fechas están entre hace 48 h y ahora", () => { /* ... */ })
it("Para ti tiene contenido y alguna imagen", () => {
  const list = getForYouTweets()
  expect(list.length).toBeGreaterThanOrEqual(15)
  expect(list.some(t => t.imageUrl)).toBe(true)
})
it("edu sigue al menos a 5 personas y hay 3 sugerencias", () => {
  expect(data.follows.filter(f => f.follower === "edu").length).toBeGreaterThanOrEqual(5)
  expect(getWhoToFollow()).toHaveLength(3)
})
```

(`data.ts` exporta `export const data: MockData`.)

- [ ] **Step 6: Ejecutarlo y ver que falla**

Run: `npm test`
Expected: FAIL (no existe `data.ts`).

- [ ] **Step 7: Crear `data.ts`, `index.ts` y las imágenes**

`data.ts`: las fechas se calculan al cargar el módulo con un ayudante `minutesAgo(n: number): string` sobre `Date.now()`, repartidas entre 5 minutos y 48 horas. Usuarios: `edu` más los de los bocetos (`juanpi` «Juan Pablo», `marta`, `bocal` «Bocal 42», `ana`, `leo`, `sara`, `dani`, `irene`, `pablo`, `lucia`, `nico`, `carla`, `hugo`, `alba`, `raul`, `eva`, `omar`) con bio, campus (`42 Madrid`, `42 Barcelona`, `42 Málaga`, `42 Urduliz`) y `joinedAt`. Los textos de los tweets salen de los bocetos (los del mapa) más otros del mismo estilo. Los recuentos de interacciones y `interactionsLastHour` siguen la forma del boceto: unos pocos muy altos (cientos), muchos medianos y algunos con 0. Imágenes: SVG pequeños (< 2 KB cada uno) hechos a mano en `public/mock/` (`banner-edu.svg`, `banner-juanpi.svg`, `banner-marta.svg`, `tweet-lienzo.svg`, `tweet-pizza.svg`, `tweet-exam.svg`), referenciados como `/mock/<archivo>.svg`. Algunos usuarios sin `bannerUrl` y sin `avatarUrl`.

- [ ] **Step 8: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS.

- [ ] **Step 9: Verificar y commit**

Run: `npm run build && npm run lint && npm test` (todo sin errores)

```bash
git add frontend/src/mocks frontend/public/mock
git commit -m "feat(frontend): add mock users, tweets and query functions"
```

---

### Tarea 4: Cálculo del mapa de «Para ti» (lógica pura)

**Files:**
- Create: `frontend/src/features/feed/forYouMap/layout.ts`, `frontend/src/features/feed/forYouMap/layout.test.ts`

**Interfaces:**
- Consumes: `Tweet` y `interactionCount` (Tarea 2).
- Produces:

```ts
export type TileRect = { id: string; x: number; y: number; width: number; height: number }
export type TileSize = "large" | "medium" | "small"

export function heatById(tweets: Tweet[]): Map<string, number>            // 0..1
export function tileWeight(tweet: Tweet): number                          // max(interacciones, 1)
export function layoutTiles(tweets: Tweet[], width: number, height: number, expandedId: string | null): TileRect[]
export function tileSize(rect: TileRect): TileSize
```

- [ ] **Step 1: Escribir los tests que fallan**

```ts
const W = 600, H = 400
it("un rectángulo por tweet, todos dentro del área", () => {
  const rects = layoutTiles(tweets, W, H, null)
  expect(rects).toHaveLength(tweets.length)
  rects.forEach(r => {
    expect(r.x).toBeGreaterThanOrEqual(0); expect(r.y).toBeGreaterThanOrEqual(0)
    expect(r.x + r.width).toBeLessThanOrEqual(W + 0.01); expect(r.y + r.height).toBeLessThanOrEqual(H + 0.01)
  })
})
it("el área es proporcional al peso", () => {
  // área / (W·H) ≈ tileWeight / suma de pesos, con tolerancia de 0,01
})
it("el expandido ocupa más o menos la mitad", () => {
  const r = layoutTiles(tweets, W, H, tweets[5].id).find(r => r.id === tweets[5].id)!
  expect((r.width * r.height) / (W * H)).toBeCloseTo(0.5, 1)
})
it("un solo tweet expandido llena el área", () => {
  const [r] = layoutTiles([tweets[0]], W, H, tweets[0].id)
  expect(r.width * r.height).toBeCloseTo(W * H)
})
it("un tweet con 0 interacciones sigue siendo visible", () => {
  const r = layoutTiles(withZero, W, H, null).find(r => r.id === "cero")!
  expect(r.width * r.height).toBeGreaterThan(0)
})
it("contenedor sin medir o lista vacía → []", () => {
  expect(layoutTiles(tweets, 0, H, null)).toEqual([])
  expect(layoutTiles([], W, H, null)).toEqual([])
})
it("ningún NaN", () => { /* todas las coordenadas de todos los casos anteriores son finitas */ })
it("racha: el máximo vale 1 y el resto es proporcional", () => {
  const heat = heatById(tweets)
  expect(Math.max(...heat.values())).toBe(1)
})
it("racha: si nadie tiene interacciones en la última hora, todo vale 0 (no NaN)", () => {
  expect([...heatById(allCold).values()].every(h => h === 0)).toBe(true)
})
it("tamaños de rectángulo", () => {
  expect(tileSize({ id: "a", x: 0, y: 0, width: 200, height: 120 })).toBe("large")
  expect(tileSize({ id: "a", x: 0, y: 0, width: 100, height: 60 })).toBe("medium")
  expect(tileSize({ id: "a", x: 0, y: 0, width: 60, height: 40 })).toBe("small")
})
```

(`tweets` es un fixture de 18 tweets con las interacciones del boceto, de 412 a 4; `withZero` añade uno con id `"cero"` y 0 interacciones; `allCold` tiene `interactionsLastHour: 0` en todos.)

- [ ] **Step 2: Ejecutarlos y ver que fallan**

Run: `npm test`
Expected: FAIL.

- [ ] **Step 3: Implementar `layout.ts`**

`layoutTiles`: si `width <= 0`, `height <= 0` o no hay tweets → `[]`. Peso de cada tweet = `tileWeight`; el del expandido = `max(suma de los demás pesos, su propio peso)`. Usar `hierarchy({ children })` + `.sum()` + `.sort()` por valor descendente + `treemap().size([width, height]).tile(treemapSquarify)`, y devolver `{ id, x: x0, y: y0, width: x1 - x0, height: y1 - y0 }` de cada hoja. `heatById`: `interactionsLastHour / máximo`, o 0 si el máximo es 0. `tileSize`: `large` si `width > 140 && height > 90`; `medium` si `width > 70 && height > 45`; si no, `small`.

- [ ] **Step 4: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS.

- [ ] **Step 5: Verificar y commit**

Run: `npm run build && npm run lint && npm test` (todo sin errores)

```bash
git add frontend/src/features/feed/forYouMap
git commit -m "feat(frontend): add treemap layout logic for the For You map"
```

---

### Tarea 5: Componentes básicos

**Files:**
- Create en `frontend/src/components/`: `avatar.ts`, `avatar.test.ts`, `Avatar.tsx`, `Button.tsx`, `Tabs.tsx`, `Modal.tsx`, `ComingSoon.tsx`, `EmptyState.tsx` y un `.module.css` para cada componente.

**Interfaces:**
- Consumes: `User` (Tarea 2), tokens (Tarea 1).
- Produces:

```ts
// avatar.ts
export function initialOf(displayName: string, username: string): string
export function avatarHue(username: string): number                 // 0 ≤ n < 360, siempre igual para el mismo username

// Componentes
export function Avatar(props: { user: User; size?: "sm" | "md" | "lg" | "xl" }): JSX.Element
export function Button(props: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "outline" | "ghost" }): JSX.Element
export function Tabs<T extends string>(props: { tabs: { id: T; label: string }[]; active: T; onChange: (id: T) => void }): JSX.Element
export function Modal(props: { open: boolean; onClose: () => void; title: string; children: ReactNode }): JSX.Element
export function ComingSoon(props: { section: string; children?: ReactNode }): JSX.Element
export function EmptyState(props: { children: ReactNode }): JSX.Element
```

- [ ] **Step 1: Escribir los tests de `avatar.ts` que fallan**

```ts
it("primera letra del nombre en mayúscula", () => expect(initialOf("juan pablo", "juanpi")).toBe("J"))
it("si no hay nombre, la del usuario", () => expect(initialOf("", "edu")).toBe("E"))
it("si no hay nada, ?", () => expect(initialOf("", "")).toBe("?"))
it("respeta tildes", () => expect(initialOf("élodie", "x")).toBe("É"))
it("no parte un emoji por la mitad", () => expect(initialOf("🎉 Fiesta", "x")).toBe("🎉"))
it("el color es estable y válido", () => {
  expect(avatarHue("marta")).toBe(avatarHue("marta"))
  expect(avatarHue("marta")).toBeGreaterThanOrEqual(0)
  expect(avatarHue("marta")).toBeLessThan(360)
})
```

- [ ] **Step 2: Ejecutarlos y ver que fallan**

Run: `npm test`
Expected: FAIL.

- [ ] **Step 3: Implementar `avatar.ts` y los componentes**

`initialOf`: el primer carácter por puntos de código (`[...s][0]`) de `displayName.trim()`, o de `username`, en mayúscula. `Avatar`: `<img>` con `alt=""` si hay `avatarUrl`; si no, un círculo con la inicial y fondo `hsl(avatarHue(username) 55% 45%)` (excepción permitida a «colores solo en tokens», porque se genera por usuario). `Modal`: con `<dialog>` nativo (`showModal()` al abrir; se cierra con Esc y al pulsar fuera; llama a `onClose`). `Tabs`: `role="tablist"` y botones `role="tab"` con `aria-selected`. `ComingSoon`: título `t("comingSoon.title")` + `t("comingSoon.body", { section })` + `children`.

- [ ] **Step 4: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS.

- [ ] **Step 5: Verificar y commit**

Run: `npm run build && npm run lint && npm test` (todo sin errores)

```bash
git add frontend/src/components
git commit -m "feat(frontend): add base UI components (Avatar, Button, Tabs, Modal, ComingSoon, EmptyState)"
```

---

### Tarea 6: Esqueleto de la app (rutas, layout, menú y columna derecha)

**Files:**
- Create: `frontend/src/app/router.tsx`, `Layout.tsx`, `Layout.module.css`, `NotFoundPage.tsx`, `ComingSoonPage.tsx`, `sessionTweetsContext.ts`, `SessionTweetsProvider.tsx`; `frontend/src/layout/Sidebar.tsx`, `Sidebar.module.css`, `RightColumn.tsx`, `RightColumn.module.css`
- Modify: `frontend/src/main.tsx`
- Delete: `frontend/src/App.tsx`, `frontend/src/App.css`

**Interfaces:**
- Consumes: componentes de la Tarea 5; `getCurrentUser`, `getWhoToFollow`, `CURRENT_USERNAME` (Tarea 3); `countWithMine` (Tarea 2).
- Produces:

```ts
// sessionTweetsContext.ts
export type SessionTweetsValue = {
  sessionTweets: Tweet[]                                  // publicados en esta sesión, más nuevo primero
  publish: (text: string, replyToId?: string) => Tweet
}
export const SessionTweetsContext: React.Context<SessionTweetsValue | null>
export function useSessionTweets(): SessionTweetsValue   // lanza un error si se usa fuera del provider

// SessionTweetsProvider.tsx
export function SessionTweetsProvider(props: { children: ReactNode }): JSX.Element

// Layout.tsx: abre el modal ＋. El contenido del modal (Composer) llega en la Tarea 8;
// hasta entonces el modal muestra un ComingSoon.
// router.tsx
export const router: ReturnType<typeof createBrowserRouter>
```

Rutas (todas hijas de `Layout`): `/` → `HomePage` (en esta tarea, un marcador provisional con el título `t("nav.home")`), `/u/:username` y `/tweet/:id` → marcadores provisionales, `/chat`, `/lienzo`, `/ajustes` → `ComingSoonPage` con la sección `t("nav.chat")`, `t("nav.canvas")` o `t("nav.settings")`, `/buscar` → `ComingSoonPage` que además muestra `t("search.youSearched", { q })` con `q` de `useSearchParams`, `*` → `NotFoundPage` (con enlace `t("notFound.backHome")` a `/`).

- [ ] **Step 1: `SessionTweetsProvider` y su hook**

`publish` construye el tweet con `createSessionTweet` (que llega en la Tarea 8). En esta tarea, el provider expone `sessionTweets: []` y un `publish` que crea un tweet mínimo con id `session-<n>` y autor `getCurrentUser()`. La Tarea 8 sustituye ese cuerpo.

- [ ] **Step 2: `Layout` y rutas**

Rejilla de tres columnas: `--sidebar-collapsed` | centro hasta `--center-max` | `--right-column`, centrada en la página. `main.tsx` renderiza `<RouterProvider router={router} />` (de `react-router/dom`) dentro de `StrictMode`. Borrar `App.tsx` y `App.css`.

- [ ] **Step 3: `Sidebar`**

`<nav aria-label={t("nav.mainMenu")}>` con `NavLink` en este orden: logo «42» (→ `/`), 🏠 Inicio (`/`, con `end`), 🔎 Buscar (`/buscar`, **solo visible por debajo de 1000 px**), 💬 Chat (`/chat`), 🎨 Lienzo (`/lienzo`), 👤 Perfil (`/u/edu`), ⚙️ Ajustes (`/ajustes`), botón ＋ (`aria-label={t("nav.compose")}`, abre el modal) y, abajo, el `Avatar` del usuario actual enlazado a su perfil (`aria-label={t("nav.myProfile")}`). Cada enlace tiene `aria-label` y un `<span>` con el nombre. La columna ocupa siempre `--sidebar-collapsed`, y el panel interior va en posición absoluta: con `:hover` o `:focus-within` se ensancha a `--sidebar-expanded` **por encima** del centro (`z-index: var(--z-sidebar)`, sombra `--shadow-overlay`) y los nombres aparecen. Transición de anchura de unos 150 ms. El enlace activo (`.active` de `NavLink`) va resaltado.

- [ ] **Step 4: `RightColumn`**

Un formulario de búsqueda (`role="search"`, input con `aria-label={t("search.label")}`) que al enviarse con texto no vacío navega a `/buscar?q=<encodeURIComponent(texto)>`; con texto vacío no hace nada. Debajo, «A quién seguir» con `getWhoToFollow()`: `Avatar`, nombre, `@usuario` (enlace a su perfil) y un botón que alterna entre `t("profile.follow")` y `t("profile.following")` con estado local por usuario. Por último, la caja `t("canvasBox.title")` / `t("canvasBox.soon")`. Por debajo de 1000 px, la columna entera tiene `display: none`; el mismo número de corte se usa en `Sidebar.module.css`, con un comentario en ambos sitios.

- [ ] **Step 5: Verificar**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Comprobación manual con `npm run dev`:
- Pasar el ratón por el menú lo despliega por encima del centro sin mover nada. Tab con el teclado también lo despliega.
- Cada enlace lleva a su página, y la activa se resalta.
- Buscar «hola» lleva a `/buscar?q=hola` y muestra «Has buscado «hola»».
- `/xyz` muestra la página 404.
- Al estrechar la ventana por debajo de 1000 px, desaparece la columna derecha y aparece 🔎 en el menú.
- El botón ＋ abre y cierra el modal (con Esc y con clic fuera).

- [ ] **Step 6: Commit**

```bash
git add -A frontend/src
git commit -m "feat(frontend): add app shell with router, sidebar and right column"
```

---

### Tarea 7: Componente de tweet

**Files:**
- Create: `frontend/src/features/tweets/TweetCard.tsx`, `TweetCard.module.css`, `TweetActions.tsx`, `TweetActions.module.css`
- Delete: `frontend/src/components/Tweet.tsx`

**Interfaces:**
- Consumes: `Tweet`, `User`, `formatTimeAgo`, `countWithMine` (Tarea 2); `Avatar` (Tarea 5).
- Produces:

```ts
export function TweetCard(props: { tweet: Tweet; retweetedBy?: User }): JSX.Element
export function TweetActions(props: { tweet: Tweet }): JSX.Element
```

- [ ] **Step 1: `TweetActions`**

Tres botones. 💬 con `t("tweet.reply")` como `aria-label` y el número de respuestas, que navega a `/tweet/:id`. 🔁 y ♥ con estado local (`useState(tweet.retweetedByMe)` / `useState(tweet.likedByMe)`), `aria-pressed`, `aria-label` que alterna entre `t("tweet.retweet")`/`t("tweet.undoRetweet")` y `t("tweet.like")`/`t("tweet.unlike")`, y el número calculado con `countWithMine` (es la lógica del `LikeButton` actual, ahora probada). Colores activos: `--color-retweet` y `--color-like`. Cada clic hace `event.stopPropagation()` para no abrir el tweet.

- [ ] **Step 2: `TweetCard`**

`<article>`. Si llega `retweetedBy`, una línea encima: «🔁 » + `t("tweet.retweetedBy", { name: retweetedBy.displayName })`. Cabecera con `Avatar`, `displayName`, `@username` (un `Link` a `/u/:username` que también para la propagación) y `formatTimeAgo(createdAt)` en un `<time dateTime>`. Texto, imagen (`<img src={imageUrl} alt="">`, esquinas redondeadas, alto máximo razonable) y `TweetActions`. Al hacer clic en el resto de la tarjeta → `navigate("/tweet/" + id)`.

- [ ] **Step 3: Sustituir el `Tweet.tsx` antiguo**

Borrar `src/components/Tweet.tsx`. Mientras no exista Siguiendo (Tarea 8), el marcador de `/` de la Tarea 6 pinta `getFollowingFeed()` con `TweetCard` para poder verlo.

- [ ] **Step 4: Verificar**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Comprobación manual:
- ♥ y 🔁 se activan y desactivan, y el número sube y baja en 1 (también en los que ya venían marcados).
- Hacer clic en ♥, 🔁 o en el @usuario **no** abre el tweet.
- Hacer clic en el texto abre `/tweet/:id`.
- Los retweets muestran «🔁 X lo retuiteó».

- [ ] **Step 5: Commit**

```bash
git add -A frontend/src
git commit -m "feat(frontend): add TweetCard with like, retweet and reply actions"
```

---

### Tarea 8: Compositor, tweets de la sesión e Inicio → «Siguiendo»

**Files:**
- Create: `frontend/src/features/tweets/composer.ts`, `composer.test.ts`, `Composer.tsx`, `Composer.module.css`; `frontend/src/features/feed/feedMerge.ts`, `feedMerge.test.ts`, `HomePage.tsx`, `HomePage.module.css`, `FollowingList.tsx`
- Modify: `frontend/src/app/SessionTweetsProvider.tsx`, `frontend/src/app/Layout.tsx`, `frontend/src/app/router.tsx`

**Interfaces:**
- Consumes: `useSessionTweets` (Tarea 6), `TweetCard` (Tarea 7), `Tabs`/`Modal`/`EmptyState` (Tarea 5), `getFollowingFeed`/`getCurrentUser` (Tarea 3).
- Produces:

```ts
// composer.ts
export const MAX_TWEET_LENGTH = 280
export function tweetLength(text: string): number                  // por puntos de código
export function canPublish(text: string): boolean
export function createSessionTweet(input: { id: string; text: string; author: User; now: number; replyToId?: string }): Tweet

// Composer.tsx
export function Composer(props: { mode?: "tweet" | "reply"; replyToId?: string; onPublished?: (tweet: Tweet) => void; autoFocus?: boolean }): JSX.Element

// feedMerge.ts
export function mergeSessionTweets(items: FeedItem[], sessionTweets: Tweet[]): FeedItem[]

// HomePage.tsx
export function HomePage(): JSX.Element    // pestañas Para ti / Siguiendo; Para ti llega en la Tarea 9
```

- [ ] **Step 1: Escribir los tests que fallan**

`composer.test.ts`:

```ts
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
})
it("crea un tweet limpio", () => {
  const t = createSessionTweet({ id: "session-1", text: "  hola  ", author: edu, now: NOW })
  expect(t).toMatchObject({ id: "session-1", text: "hola", likeCount: 0, replyCount: 0, retweetCount: 0,
    likedByMe: false, retweetedByMe: false, interactionsLastHour: 0, createdAt: new Date(NOW).toISOString() })
  expect(t.replyToId).toBeUndefined()
})
```

`feedMerge.test.ts`:

```ts
it("los de la sesión van delante, del más nuevo al más viejo", () => {
  const merged = mergeSessionTweets(feed, [nuevo2, nuevo1])
  expect(merged.slice(0, 2).map(i => i.tweet.id)).toEqual([nuevo2.id, nuevo1.id])
  expect(merged).toHaveLength(feed.length + 2)
})
it("las respuestas de la sesión no entran en las listas", () =>
  expect(mergeSessionTweets(feed, [respuesta])).toEqual(feed))
```

- [ ] **Step 2: Ejecutarlos y ver que fallan**

Run: `npm test`
Expected: FAIL.

- [ ] **Step 3: Implementar `composer.ts` y `feedMerge.ts`; enchufar `createSessionTweet` en el provider**

`publish(text, replyToId)` del provider: crea con `createSessionTweet` (id `session-<contador>`, autor `getCurrentUser()`, `now: Date.now()`), lo añade **delante** de `sessionTweets` y lo devuelve.

- [ ] **Step 4: Ejecutar los tests y ver que pasan**

Run: `npm test`
Expected: PASS.

- [ ] **Step 5: `Composer`, `HomePage` y `FollowingList`**

`Composer`: `Avatar` del usuario actual, un `<textarea>` con el placeholder `t("composer.placeholder")` (o `t("composer.replyPlaceholder")` en modo `reply`), el contador `t("composer.remaining", { count: MAX_TWEET_LENGTH - tweetLength(text) })` (en rojo si es negativo), 🖼️ desactivado con `title={t("composer.addImage")}` y el botón `t("composer.publish")` / `t("composer.reply")` desactivado si `!canPublish(text)`. Al publicar llama a `publish`, vacía el texto y llama a `onPublished`.
`Layout`: el modal ＋ contiene `<Composer autoFocus onPublished={cerrar el modal} />`.
`HomePage`: cabecera `t("nav.home")` + `Tabs` (`forYou` | `following`, por defecto `forYou`, estado local). En `following`: `Composer` arriba y `FollowingList`. En `forYou`, de momento un `EmptyState` provisional (la Tarea 9 lo sustituye). `FollowingList`: `mergeSessionTweets(getFollowingFeed(), sessionTweets)` pintado con `TweetCard` (pasando `retweetedBy` en los retweets), o `EmptyState` con `t("following.empty")` si está vacío. La ruta `/` usa `HomePage`.

- [ ] **Step 6: Verificar**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Comprobación manual:
- En «Siguiendo», publicar «hola» lo pone el primero de la lista.
- Desde ＋, publicar cierra el modal, y el tweet aparece en «Siguiendo».
- Solo espacios no deja publicar.
- El contador baja y se pone en rojo al pasar de 280.

- [ ] **Step 7: Commit**

```bash
git add -A frontend/src
git commit -m "feat(frontend): add composer, session tweets and Following tab"
```

---

### Tarea 9: Inicio → «Para ti» (el mapa)

**Files:**
- Create: `frontend/src/features/feed/forYouMap/ForYouMap.tsx`, `ForYouMap.module.css`
- Modify: `frontend/src/features/feed/HomePage.tsx`

**Interfaces:**
- Consumes: `layoutTiles`, `heatById`, `tileSize`, `interactionCount` (Tareas 2 y 4); `getForYouTweets` (Tarea 3); `Avatar`, `EmptyState` (Tarea 5); `TweetActions` (Tarea 7).
- Produces: `export function ForYouMap(): JSX.Element`, que `HomePage` pinta en la pestaña `forYou`. A la derecha de las pestañas, o encima del mapa, se ve `t("home.period")`.

- [ ] **Step 1: Datos y medidas**

`const [tweets] = useState(() => getForYouTweets())`, para que la lista no cambie mientras estás en la página. Los me gusta no recalculan los tamaños (lo pide el diseño). `heat = useMemo(() => heatById(tweets))`. El contenedor del mapa se mide con un `ResizeObserver` en un `useEffect` (que hace `disconnect` al desmontar) y guarda `{ width, height }` en el estado. Alto del contenedor: el alto visible restante bajo las pestañas, con `calc(100dvh - <alto de la cabecera y las pestañas>)` y un mínimo de 360 px. `expandedId` en el estado. `rects = useMemo(() => layoutTiles(tweets, width, height, expandedId))`. Si `tweets` está vacío → `EmptyState` con `t("map.empty")`.

- [ ] **Step 2: Rectángulos**

Por cada rect, un **envoltorio** `div` con `key={id}`, `position: absolute` y `left/top/width/height` en el `style`, con `transition: left, top, width, height` de 400 ms (la regla global de movimiento reducido de la Tarea 1 la anula). El fondo es `color-mix(in srgb, var(--color-heat-hot) <heat·100>%, var(--color-heat-cold))`. El envoltorio es **siempre el mismo elemento** (así la animación funciona al expandir). Dentro:
- Si no está expandido: un `<button>` que lo llena, con `aria-label` y `title` = `t("map.tileLabel", { username, text, interactions: t("map.interactions", { count }) })`. Su contenido depende de `tileSize`: `large` → `@usuario`, el texto (cortado con `line-clamp` para que nunca quede media línea) y `t("map.interactions", { count })`; `medium` → `@usuario` y el número; `small` → solo el número. Al hacer clic → `setExpandedId(id)`.
- Si está expandido: un `<article>` (no un botón, porque contiene botones) con `Avatar`, nombre, `@usuario` (enlace), `formatTimeAgo`, el texto completo, la imagen si la tiene, `<TweetActions tweet={…} />`, un enlace `t("tweet.viewReplies", { count: replyCount })` a `/tweet/:id` y un botón ✕ (`aria-label={t("common.close")}`) que hace `setExpandedId(null)`.

Texto blanco sobre los dos extremos de color. Hacer clic en otro rectángulo mientras uno está expandido cambia la expansión a ese.

- [ ] **Step 3: Leyenda**

Debajo del mapa: `t("map.legendCold")`, una barra con un degradado de `--color-heat-cold` a `--color-heat-hot` y `t("map.legendHot")`.

- [ ] **Step 4: Verificar**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Comprobación manual (compararlo con el boceto `.superpowers/brainstorm/19269-1796052615/content/para-ti-mapa-v2.html`, modo 2):
- Los rectángulos grandes muestran el texto sin cortes a media línea y los pequeños solo el número.
- Pasar el ratón por un rectángulo enseña el tweet completo.
- Al hacer clic, el rectángulo pasa a ocupar la mitad del mapa con animación y los demás se recolocan.
- ♥ y 🔁 funcionan dentro del expandido sin que el mapa se mueva.
- ✕ cierra el expandido.
- Al redimensionar la ventana, el mapa se recalcula.
- Con «Reducir movimiento» activado en el sistema, no hay animación.

- [ ] **Step 5: Commit**

```bash
git add -A frontend/src
git commit -m "feat(frontend): add For You treemap with expandable tweets"
```

---

### Tarea 10: Perfil

**Files:**
- Create: `frontend/src/features/profile/ProfilePage.tsx`, `ProfileHeader.tsx`, `ProfilePage.module.css`, `ProfileHeader.module.css`
- Modify: `frontend/src/app/router.tsx`

**Interfaces:**
- Consumes: `getUser`, `getUserTweets`, `getUserLikes`, `isFollowing`, `CURRENT_USERNAME` (Tarea 3); `countWithMine`, `formatJoinedDate` (Tarea 2); `Avatar`, `Button`, `Tabs`, `EmptyState` (Tarea 5); `TweetCard` (Tarea 7); `useSessionTweets` (Tarea 6); `mergeSessionTweets` (Tarea 8).
- Produces:

```ts
export function ProfileRoute(): JSX.Element                 // lee :username y pinta <ProfilePage key={username} …/>
export function ProfilePage(props: { username: string }): JSX.Element
export function ProfileHeader(props: { user: User; isMe: boolean; tweetCount: number }): JSX.Element
```

- [ ] **Step 1: `ProfileRoute` con `key`**

`ProfileRoute` lee `useParams().username` y pinta `<ProfilePage key={username.toLowerCase()} username={username} />`. La `key` hace que, al pasar de `/u/juanpi` a `/u/marta`, React empiece de cero: pestaña, Seguir y me gusta no se arrastran (Review Focus 2). En `router.tsx`, `/u/:username` → `ProfileRoute`.

- [ ] **Step 2: `ProfilePage`**

`const user = getUser(username)`. Si no existe → `EmptyState` con `t("profile.notFound")`. Lista de tweets: `getUserTweets(user.username)`, y si `isMe` además `mergeSessionTweets(…, sessionTweets)`. El número de tweets son los elementos de tipo `tweet` de esa lista. La barra superior es un botón «←» (`aria-label={t("common.back")}`, `navigate(-1)`) más `displayName` y `t("profile.tweetCount", { count })`. Después van `ProfileHeader` y `Tabs` (`tweets` | `likes`, por defecto `tweets`): en `tweets` se pinta la lista con `TweetCard` (y `retweetedBy` en los retweets), y en `likes` se pinta `getUserLikes(user.username)`. Si alguna está vacía, `EmptyState` con `t("profile.noTweets")` o `t("profile.noLikes")`.

- [ ] **Step 3: `ProfileHeader`**

- **Portada:** `<img>` con `bannerUrl` o, si no hay, un `div` con un degradado de `--color-accent` a `--color-surface-hover`. Proporción aproximada de 3:1.
- **Avatar y botones:** `Avatar size="xl"` montado sobre el borde inferior de la portada (margen negativo de la mitad de su tamaño) con un borde del color de la superficie. Los botones van a la derecha:
  - Si `isMe`: `Button variant="outline" disabled title={t("comingSoon.title")}` con `t("profile.editProfile")`.
  - Si no: `Link` a `/chat` con «✉️ » + `t("profile.message")`, y `Button` Seguir/Siguiendo con estado local `useState(isFollowing(user.username))`.
- **Debajo:** `displayName`, `@username`, `bio`, 📍 `campus`, 📅 `t("profile.joined", { date: formatJoinedDate(joinedAt) })` y los contadores: `followingCount` + `t("profile.followingLabel")`, y `countWithMine(followersCount, isFollowing(…), siguiendoAhora)` + `t("profile.followersLabel", { count })`.

- [ ] **Step 4: Verificar**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Comprobación manual:
- `/u/juanpi` muestra portada, datos y Mensaje/Seguir.
- Seguir suma 1 a los seguidores y volver a pulsar lo resta.
- `/u/edu` muestra «Editar perfil» desactivado y los tweets publicados en la sesión.
- `/u/EDU` funciona igual que `/u/edu`.
- `/u/nadie` muestra «Este usuario no existe».
- Desde el perfil de juanpi, pinchar en `@marta` dentro de un tweet abre el perfil de marta con la pestaña Tweets y sin Seguir arrastrado.
- ← vuelve atrás.

- [ ] **Step 5: Commit**

```bash
git add -A frontend/src
git commit -m "feat(frontend): add profile page with banner, follow and tabs"
```

---

### Tarea 11: Página de un tweet y comprobación final

**Files:**
- Create: `frontend/src/features/tweets/TweetPage.tsx`, `TweetPage.module.css`
- Modify: `frontend/src/app/router.tsx`

**Interfaces:**
- Consumes: `getTweet`, `getReplies` (Tarea 3); `useSessionTweets` (Tarea 6); `TweetCard`, `TweetActions` (Tarea 7); `Composer` (Tarea 8); `formatFullDate` (Tarea 2); `Avatar`, `EmptyState` (Tarea 5).
- Produces:

```ts
export function TweetRoute(): JSX.Element                 // lee :id y pinta <TweetPage key={id} id={id} />
export function TweetPage(props: { id: string }): JSX.Element
```

- [ ] **Step 1: `TweetRoute` y `TweetPage`**

`TweetRoute` lee `useParams().id` y pinta `<TweetPage key={id} id={id} />` (Review Focus 2). `TweetPage` busca el tweet con `getTweet(id) ?? sessionTweets.find(t => t.id === id)`, porque un tweet publicado en la sesión también tiene página (Review Focus 5). Si no existe → `EmptyState` con `t("tweet.notFound")`.

- Barra superior: «←» (`navigate(-1)`) y `t("tweet.title")`.
- El tweet principal en grande, **sin** el clic que navega: `Avatar`, nombre, `@usuario` (enlace), texto en `--font-size-xl`, imagen, `formatFullDate(createdAt)` en un `<time>` y `TweetActions`.
- Debajo, `<Composer mode="reply" replyToId={id} />`.
- Al final, las respuestas: `getReplies(id)` seguidas de las de la sesión con `replyToId === id` (las de la sesión, de la más antigua a la más nueva). Cada una es un `TweetCard`. Si no hay ninguna, `EmptyState` con `t("tweet.noReplies")`.

En `router.tsx`, `/tweet/:id` → `TweetRoute`.

- [ ] **Step 2: Verificar la tarea**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Comprobación manual:
- Abrir un tweet desde Siguiendo muestra su página con las respuestas.
- Responder añade la respuesta al final y no aparece en Siguiendo.
- Abrir una respuesta lleva a su propia página y no arrastra el estado de la anterior.
- Un tweet publicado en la sesión se abre en su página.
- `/tweet/xyz` muestra «Este tweet no existe».

- [ ] **Step 3: Commit**

```bash
git add -A frontend/src
git commit -m "feat(frontend): add tweet page with replies"
```

- [ ] **Step 4: Comprobación final de la rama**

Run: `npm run build && npm run lint && npm test` (todo sin errores)
Run: `grep -rnE "https?://" src --include=*.ts --include=*.tsx --include=*.css --include=*.json | grep -v "^src/.*test"` → sin resultados (Review: sin recursos externos).
Run: `grep -rnE "#[0-9a-fA-F]{3,8}\b" src --include=*.css | grep -v tokens.css` → sin resultados.
Recorrido manual completo: Inicio (las dos pestañas) → expandir en el mapa → abrir un tweet → responder → ir al perfil del autor → seguirle → volver → ＋ publicar → verlo en Siguiendo y en `/u/edu` → Chat, Lienzo y Ajustes («Próximamente») → buscar → ventana estrecha.

- [ ] **Step 5: Commit final si el recorrido ha obligado a corregir algo**

```bash
git add -A frontend/src
git commit -m "fix(frontend): polish after final walkthrough"
```
