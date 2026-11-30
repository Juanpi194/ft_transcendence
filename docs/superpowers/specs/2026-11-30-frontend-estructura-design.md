# Frontend: estructura de la app (layout, feed, perfil y tweet)

- **Fecha:** 2026-11-30
- **Rama:** `frontend/structure`
- **Estado:** borrador para aprobar

## Por qué

Queremos el esqueleto navegable del Twitter de 42: un menú lateral para moverse, un feed, un perfil y la página de un tweet. Sobre esa base, el resto del equipo podrá ir enchufando chat, lienzo, ajustes y búsqueda. Todo funcionará con **datos falsos**, y se conectará al backend cuando la estructura esté terminada (el backend aún no tiene tweets: solo el modelo `User` y un `/register` provisional).

El detalle que diferencia la app es la pestaña **«Para ti»**: en lugar de una lista, es un **mapa de tweets al estilo del mapa del Nasdaq**, donde los tweets con más interacciones ocupan más espacio.

Todo el equipo es nuevo en frontend. El código tiene que poder leerlo y ampliarlo alguien que está aprendiendo React.

## Objetivos

1. Layout de tres columnas: menú lateral de iconos, contenido en el centro y columna derecha con búsqueda y sugerencias.
2. Navegación con React Router entre Inicio, Perfil y la página de un tweet. Chat, Lienzo, Ajustes y Búsqueda llevan a páginas «Próximamente».
3. Inicio con dos pestañas: **Para ti** (mapa) y **Siguiendo** (lista cronológica).
4. Perfil de cualquier usuario en `/u/:username`, con portada.
5. Página de un tweet en `/tweet/:id`, con sus respuestas.
6. Acciones de un tweet: me gusta, retweet, responder y mostrar una imagen si la tiene.
7. Publicar un tweet desde el feed y desde el botón ＋ del menú.

## No objetivos (para esta rama)

- Conectar con el backend, login u OAuth de 42. El usuario actual es siempre `edu`, definido en los datos falsos.
- Chat, lienzo, ajustes y búsqueda reales. Solo existen como páginas «Próximamente».
- Editar el perfil. El botón se ve, pero está desactivado.
- Subir imágenes. Las imágenes vienen de los datos falsos, y el botón 🖼️ del compositor está desactivado.
- Que algo se guarde: al recargar la página se pierden los me gusta, los retweets, los seguimientos y los tweets publicados.
- Idiomas distintos del español (los textos sí se preparan para traducirse; ver «Textos»).
- Una versión móvil completa. Solo se adapta a pantallas estrechas (ver «Layout»).

## Anti-objetivos (sería un fracaso aunque funcionara)

- Código que un compañero que empieza con React no sabe seguir: lógica escondida, abstracciones de más o trucos.
- Un mapa ilegible, con textos cortados a la mitad o rectángulos en los que no se entiende nada.
- Datos falsos desperdigados por los componentes, de forma que conectar el backend obligue a buscarlos uno a uno.

## Restricciones

- **Stack ya instalado** en `frontend/`: React 19.3, TypeScript 7, Vite 8 y `react-router` 8.5.1. `@tanstack/react-query` y `zustand` están instalados pero esta rama no los usa.
- **Nginx** (`frontend/nginx.conf`) ya devuelve `index.html` para cualquier ruta que no sea un archivo, así que las rutas del navegador funcionan también en Docker. El proxy de `/api` no se toca.
- **Lint:** `oxlint` con la configuración actual. TypeScript con `noUnusedLocals` y `noUnusedParameters`. `npm run build` y `npm run lint` tienen que pasar sin errores.
- **Dependencias nuevas permitidas:** `d3-hierarchy` (+ `@types/d3-hierarchy`), `i18next` + `react-i18next` y `vitest`. Cualquier otra, hay que consultarla antes.
- **Sin recursos externos.** Imágenes, avatares y fuentes se sirven desde el propio proyecto, para que la app funcione sin internet el día de la evaluación.

## Enfoques considerados

¿Cómo fingir los datos mientras no haya API?

| | Enfoque | A favor | En contra |
|---|---|---|---|
| **A** ✅ | **Datos falsos en archivos TypeScript que los componentes importan directamente.** | Es lo más sencillo de entender y de montar. No hay que aprender nada más. | Cuando llegue la API habrá que tocar los componentes que importan los datos. Cada componente tiene su propio estado, así que un me gusta del mapa no se ve en el perfil. |
| B | Una capa `api/` falsa con funciones que devuelven promesas, consumida con TanStack Query. | Conectar el backend solo cambia esa capa. Enseña el patrón definitivo. | Hay que aprender TanStack Query antes de tener nada en pantalla. |
| C | Peticiones reales interceptadas en el navegador con MSW. | Es lo más realista. | Obliga a fijar ahora las URLs de la API sin el equipo de backend. Es otra herramienta más. |

**Elegido: A.** El equipo quiere terminar primero la estructura y conectar después. Para que ese día duela poco:

- Todos los datos falsos viven en **una sola carpeta**, `src/mocks/`.
- Los tipos (`User`, `Tweet`...) viven en un archivo propio, `src/types.ts`, y le sirven al backend como referencia de qué tiene que devolver.
- Los componentes importan de `mocks/` a través de funciones con nombre claro (`getUser(username)`, `getFollowingFeed()`...), no recorriendo arrays a mano. Así, conectar la API consistirá en cambiar esas importaciones.

## Diseño

### Layout

```
┌────┬──────────────────────────────┬───────────────┐
│ 42 │  (contenido de la página)    │ 🔎 Buscar     │
│ 🏠 │                              │               │
│ 💬 │                              │ A quién       │
│ 🎨 │                              │ seguir        │
│ 👤 │                              │               │
│ ⚙️ │                              │ Lienzo en     │
│ ＋ │                              │ vivo          │
│ 🙂 │                              │               │
└────┴──────────────────────────────┴───────────────┘
```

Una **ruta de layout** de React Router pinta el menú y la columna derecha una sola vez. Al navegar solo cambia el centro (`<Outlet />`).

**Menú lateral (izquierda)**
- Es estrecho y **solo muestra iconos**. Al pasar el ratón por encima, el menú entero **se despliega por encima del contenido** (no lo empuja), con sombra, y enseña los nombres. Al salir, se recoge.
- También se despliega cuando el foco del teclado está dentro (`:focus-within`), para poder usarlo sin ratón. Cada enlace tiene `aria-label`, aunque el texto no se vea.
- Elementos, en este orden: logo 42 (→ `/`), 🏠 Inicio (`/`), 💬 Chat (`/chat`), 🎨 Lienzo (`/lienzo`), 👤 Perfil (`/u/edu`), ⚙️ Ajustes (`/ajustes`), botón **＋** (abre el compositor en una ventana modal) y, abajo del todo, el avatar del usuario actual (→ su perfil).
- La sección actual se resalta.

**Columna derecha**
- Caja de búsqueda: al pulsar Enter lleva a `/buscar?q=<texto>`.
- «A quién seguir»: 3 usuarios falsos que `edu` no sigue, cada uno con un botón Seguir/Siguiendo que cambia solo en esa caja.
- «Lienzo en vivo»: una caja reservada con el texto «Próximamente».

**Pantallas estrechas:** por debajo de un ancho que decide quien lo construya (alrededor de 1000 px), la columna derecha desaparece y aparece **🔎 Buscar** en el menú, entre Inicio y Chat. El buscador nunca aparece en los dos sitios a la vez.

### Rutas

| Ruta | Página |
|---|---|
| `/` | Inicio, con las pestañas Para ti / Siguiendo (por defecto, Para ti) |
| `/u/:username` | Perfil. Si el usuario no existe: «Este usuario no existe». |
| `/tweet/:id` | Tweet con sus respuestas. Si no existe: «Este tweet no existe». |
| `/chat`, `/lienzo`, `/ajustes` | Página «Próximamente» con el nombre de la sección |
| `/buscar?q=…` | «Próximamente», mostrando lo que se buscó |
| cualquier otra | Página 404 con enlace a Inicio |

### Un tweet

Es el componente que más se repite: en Siguiendo, en el perfil, en las respuestas y en el tweet expandido del mapa. Evoluciona a partir del `Tweet.tsx` y el `LikeButton` actuales, y mantiene su lógica de recuento (los me gusta de los demás más el mío).

- **Cabecera:** avatar, nombre visible, `@usuario` (enlace a su perfil) y hace cuánto se publicó («hace 2 h»).
- **Cuerpo:** el texto y, si la tiene, una imagen.
- **Barra de acciones:**
  - 💬 número de respuestas, que lleva a `/tweet/:id`.
  - 🔁 retweet, que se activa y desactiva y actualiza su número.
  - ♥ me gusta, que se activa y desactiva y actualiza su número.
- Al hacer clic en el cuerpo del tweet se va a `/tweet/:id`.
- **Retweets:** en las listas (Siguiendo y la pestaña Tweets del perfil), un retweet se muestra como el tweet original con una línea encima: «🔁 Juan Pablo lo retuiteó».

### Inicio → «Para ti» (el mapa)

Hay un boceto funcional en `.superpowers/brainstorm/19269-1796052615/content/para-ti-mapa-v2.html`, en modo 2. Está en la carpeta local, fuera de git.

- **Qué entra:** los tweets publicados en las **últimas 24 horas**, como máximo 30, los que tengan más interacciones. Las respuestas no entran, solo los tweets principales. Si no hay ninguno, un mensaje de estado vacío.
- **Tamaño de cada rectángulo:** proporcional a sus interacciones, es decir, me gusta + respuestas + retweets.
- **Color:** indica si el tweet está **en racha**. `racha = interacciones en la última hora / máximo de interacciones en la última hora entre los tweets del mapa`, un valor de 0 a 1. El 0 es gris azulado («tranquilo») y el 1 es azul vivo («en racha»). Debajo del mapa hay una leyenda que lo explica.
- **Qué se ve dentro de cada rectángulo**, según su tamaño:
  - Grande: `@usuario`, el texto y el número de interacciones.
  - Mediano: `@usuario` y el número.
  - Pequeño: solo el número.

  Siempre lleva un `title` y un `aria-label` con el tweet completo. Cada rectángulo es un botón, así que se puede usar con el teclado.
- **Al hacer clic en un rectángulo (lo que en el boceto es el modo 2):**
  - El tweet pasa a pesar tanto como todos los demás juntos, así que ocupa más o menos la mitad del mapa.
  - Los demás **se recolocan con una animación** de unos 0,4 s.
  - El tweet expandido muestra el tweet completo con su barra de acciones (que funciona), el enlace «Ver las N respuestas →» (va a `/tweet/:id`) y un botón ✕ para cerrar.
  - Si se hace clic en otro rectángulo mientras uno está expandido, la expansión pasa a ese.
  - Dar me gusta o hacer retweet desde el tweet expandido actualiza sus números, pero **no recalcula los tamaños del mapa** mientras estás en él. Si no, el mapa se movería debajo del ratón.
- **Cómo se calcula:** las posiciones salen de `d3-hierarchy` (`treemap` con `treemapSquarify`) a partir del tamaño real del contenedor, que se mide con un `ResizeObserver`. React pinta los rectángulos como `div` con posición absoluta. La animación son transiciones CSS de posición y tamaño, y para eso cada rectángulo mantiene su `key` entre un cálculo y el siguiente.
- **Movimiento reducido:** si el sistema tiene activado `prefers-reduced-motion`, no hay animación.
- **Alto del mapa:** ocupa el alto visible de la columna central bajo las pestañas.

### Inicio → «Siguiendo»

- Arriba está el **compositor**: avatar, área de texto «¿Qué está pasando?», contador de 280 caracteres, botón 🖼️ desactivado y botón Publicar (desactivado si el texto está vacío o pasa de 280).
- Debajo va la lista cronológica (lo más nuevo arriba) de tweets y retweets de la gente a la que sigue `edu`, más los suyos. Las respuestas no aparecen en la lista: se ven en la página de cada tweet.
- Hacer retweet en esta rama solo cambia el botón y el número. El retweet no aparece como elemento nuevo en las listas.
- **Tweets publicados durante la sesión:** viven en un estado compartido sencillo (un Context de React dentro del layout). Así, un tweet publicado desde el modal ＋ también aparece arriba en Siguiendo y en el perfil de `edu`. Al recargar se pierden.

### Perfil (`/u/:username`)

```
← Juan Pablo · 128 tweets
┌──────────────── portada ────────────────┐
└─────────────────────────────────────────┘
 (avatar)                 [✉️ Mensaje] [Seguir]
 Juan Pablo
 @juanpi
 Bio corta…
 📍 42 Madrid   📅 Se unió en noviembre de 2026
 42 siguiendo   137 seguidores
 ─[ Tweets ]─────[ Me gusta ]──────────────
 (lista de tweets)
```

- **Cabecera:** «← Nombre» (vuelve atrás en el historial) y el número de tweets.
- **Portada:** la imagen de portada o, si no tiene, un degradado. El avatar va montado sobre el borde inferior.
- **Botones:**
  - En el perfil de otra persona: «✉️ Mensaje» (→ `/chat`) y «Seguir/Siguiendo», que se activa y desactiva y actualiza el número de seguidores.
  - En el perfil propio: «Editar perfil», desactivado y con el texto «Próximamente».
- **Datos:** nombre visible, `@usuario`, bio, 📍 campus, 📅 fecha de alta, siguiendo y seguidores.
- **Pestañas:**
  - **Tweets:** sus tweets y sus retweets (sin respuestas), en orden cronológico.
  - **Me gusta:** los tweets a los que ha dado me gusta.

### Tweet (`/tweet/:id`)

- Cabecera «← Tweet».
- El tweet principal en grande, con la fecha completa y su barra de acciones.
- Un compositor de respuesta. La respuesta se añade a la lista en local.
- La lista de respuestas, cada una como un tweet normal. Solo se muestra un nivel: las respuestas a respuestas no se anidan aquí, pero cada respuesta enlaza a su propia página `/tweet/:id`.

### Datos falsos (`src/mocks/`)

- **Tipos en `src/types.ts`**, como mínimo:
  - `User`: id, username, displayName, avatarUrl (opcional), bannerUrl (opcional), bio, campus, joinedAt, followersCount, followingCount.
  - `Tweet`: id, autor, text, imageUrl (opcional), createdAt, likeCount, replyCount, retweetCount, likedByMe, retweetedByMe, replyToId (opcional) e interactionsLastHour.
  - Un tipo de elemento de lista que sea o un tweet o un retweet (quién lo retuiteó más el tweet original).
- **Volumen:** unos 15 usuarios y unos 40 tweets, que incluyan imágenes, retweets y respuestas, quién sigue a quién y algunos me gusta de cada usuario. Se incluyen `edu` (el autor de los tweets del `App.tsx` actual) y los usuarios de los bocetos.
- **Fechas relativas al momento de cargar** (por ejemplo, «hace 3 h» se calcula con `Date.now()`). Así, el mapa de las últimas 24 h siempre tiene contenido. Hay tweets de entre los últimos 5 minutos y las últimas 48 horas.
- **Avatares:** si no hay imagen, un círculo de color con la inicial. Las pocas imágenes (portadas y fotos de tweets) son archivos pequeños dentro de `public/mock/`.
- **Funciones de acceso con nombre claro** (`getUser`, `getTweet`, `getReplies`, `getFollowingFeed`, `getForYouTweets`, `getUserTweets`, `getUserLikes`, `getWhoToFollow`...). Los componentes usan estas funciones, nunca los arrays directamente.

### Estilos

- **CSS Modules**, un `.module.css` por componente.
- **`src/styles/tokens.css`** con variables CSS para colores (incluidos los dos extremos del color de racha), espacios, radios, tamaños de letra, capas (`z-index`) y anchos de las columnas. Es el inicio del design system.
- **Un solo tema (claro).** Como todos los colores salen de variables, un modo oscuro futuro será redefinirlas.
- **Componentes reutilizables básicos** en `src/components/`: Avatar, Button, Tabs, Modal, ComingSoon y EmptyState.
- Se elimina lo que queda de la plantilla de Vite: el contenido de `App.css` e `index.css`, `hero.png`, `react.svg` y `vite.svg`.

### Textos

- **Todos los textos visibles pasan por `t("...")`** de `react-i18next`. De momento solo hay un archivo, `es.json`. Añadir un idioma consistirá en añadir otro archivo.
- **Plurales con los plurales de i18next** («1 respuesta» / «3 respuestas»).
- **Fechas** («hace 2 h», «Se unió en noviembre de 2026») con `Intl.RelativeTimeFormat` e `Intl.DateTimeFormat` en `es`.

### Estructura de carpetas (orientativa)

```
src/
  app/            router, Layout, Context de tweets de la sesión
  layout/         Sidebar, RightColumn
  components/     Avatar, Button, Tabs, Modal, ComingSoon, EmptyState
  features/
    tweets/       Tweet, TweetActions, Composer, TweetPage
    feed/         HomePage, ForYouMap, FollowingList
    profile/      ProfilePage, ProfileHeader
  mocks/          users.ts, tweets.ts y funciones de acceso
  i18n/           index.ts, es.json
  styles/         tokens.css
  types.ts
```

### Comprobaciones

- **Vitest solo para la lógica pura:** los pesos y la racha del mapa, el formato «hace X», el filtrado de las últimas 24 h y la construcción de la lista de Siguiendo.
- **Lo visual se comprueba a mano** en el navegador con `npm run dev`.
- `npm run build` y `npm run lint` pasan.

## Lo que queda para quien lo construya

- Medidas exactas, el punto de corte para pantallas estrechas, los valores concretos de los colores y la duración de las animaciones.
- Cómo se reparte el código en componentes más allá de la estructura orientativa.
- Cuántos datos falsos hay exactamente y su contenido.
- Si la pestaña activa de Inicio se guarda en la URL o solo en el estado.

## Decisiones tomadas por Claude (revisad que os cuadran)

- Tamaño del mapa = interacciones de las últimas 24 h. Color = racha de la última hora. Como máximo 30 tweets.
- Buscador solo en la columna derecha, y 🔎 en el menú solo en pantallas estrechas.
- Chat, Lienzo, Ajustes y Búsqueda llevan a páginas «Próximamente».
- El botón ＋ abre el compositor en un modal. Los tweets publicados se comparten con un Context de React y se pierden al recargar.
- «Editar perfil» y 🖼️ están desactivados.
- Solo se muestra un nivel de respuestas en la página de un tweet. Las respuestas no aparecen en el mapa, en Siguiendo ni en la pestaña Tweets del perfil.
- Dar me gusta o hacer retweet desde el mapa no recalcula los tamaños mientras estás en él. Hacer retweet solo cambia el botón y el número.
- CSS Modules + `tokens.css`, un solo tema, carpetas por funcionalidad, `t("...")` desde el principio con solo español, y Vitest para la lógica pura.
- Nada de recursos externos: imágenes de prueba en `public/mock/` y avatares con iniciales.
- El menú también se despliega con el foco del teclado, y el mapa respeta `prefers-reduced-motion`.
