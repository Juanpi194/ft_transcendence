# Frontend: estructura de la app

## Idea general

El frontend es una app de **React 19 + TypeScript** hecha con **Vite**, en la carpeta `frontend/`. Es el Twitter de 42: un menú lateral, un feed, el perfil de un usuario y la página de un tweet.

- **Router:** `react-router` pinta una página u otra según la URL, sin recargar el navegador (una SPA, *single page application*).
- **Estilos:** CSS Modules, uno por componente, con las medidas y los colores en variables comunes.
- **Textos:** todos en español y en un solo archivo (`i18n/es.json`), para poder traducirlos más adelante.
- **Datos:** todavía **falsos**. Viven en `src/mocks/` y se pierden al recargar (los me gusta, los seguimientos y los tweets publicados no se guardan). El backend aún no tiene tweets.

La pestaña **Para ti** es el detalle que nos diferencia: en vez de una lista es un mapa de rectángulos al estilo del mapa del Nasdaq, donde los tweets con más interacciones ocupan más espacio.

La spec con las decisiones y el porqué está en `docs/superpowers/specs/2026-11-30-frontend-estructura-design.md`.

## Cómo arrancarlo y probarlo

Los comandos de `npm` se ejecutan dentro de `frontend/`. La primera vez, o cuando cambie `package.json`:

```bash
npm install
```

- `npm run dev`: servidor de desarrollo de Vite en http://localhost:5173. Recarga la página al guardar. Las peticiones a `/api/...` se reenvían a FastAPI (`localhost:8000`) quitando el prefijo, igual que hace Nginx en Docker, así el código del front es el mismo en los dos casos. Para que `/api` conteste, el backend tiene que estar encendido; con los datos falsos de ahora no hace falta.
- `npm test`: ejecuta los tests una vez con Vitest. Están junto al código que prueban (`algo.test.ts`) y cubren la **lógica** (cálculo del mapa, contadores, fechas, datos falsos), no los componentes.
- `npm run build`: primero `tsc -b`, que **comprueba los tipos** y falla si hay un error o una variable sin usar, y después `vite build`, que deja la web compilada en `dist/`.
- `npm run lint`: `oxlint`, que busca fallos habituales. Tiene que acabar sin avisos.
- `make run` (desde la raíz del proyecto): a diferencia de `npm run dev`, construye con Docker todo el stack (base de datos, backend y frontend con Nginx) y espera a que responda en http://localhost:8080. Es lo más parecido a producción. `make logs` muestra los logs y `make down` lo apaga.

Antes de dar por buena una tarea: `npm run build && npm run lint && npm test`.

## Mapa de carpetas (`frontend/src`)

- `main.tsx`: el punto de entrada. Importa los estilos y los textos y le da el router a React.
- `app/`: el esqueleto de la app.
  - `router.tsx`: la tabla de rutas (qué página sale en cada URL).
  - `Layout.tsx`: lo que no cambia al navegar (menú izquierdo y columna derecha) y el hueco del centro (`<Outlet />`) donde se pinta la página de la ruta.
  - `ComingSoonPage.tsx`, `NotFoundPage.tsx` y `placeholders.tsx`: páginas «Próximamente» y «Esta página no existe».
  - `SessionTweetsProvider.tsx` y `sessionTweetsContext.ts`: guardan los tweets que publicas mientras la app está abierta.
- `layout/`: las dos columnas fijas, `Sidebar` (menú) y `RightColumn` (buscador y sugerencias).
- `components/`: piezas pequeñas y reutilizables que no saben nada de tweets (`Button`, `Modal`, `Tabs`, `Avatar`, `EmptyState`, `ComingSoon`).
- `features/`: una carpeta por área de la app, con sus páginas y sus componentes.
  - `feed/`: la página de Inicio, el mapa de «Para ti» (`forYouMap/`) y la lista de «Siguiendo».
  - `profile/`: la página y la cabecera de un perfil.
  - `tweets/`: la tarjeta de un tweet, sus botones, el compositor y la página de un tweet con sus respuestas.
- `lib/`: funciones sueltas sin React (contadores, fechas), con sus tests.
- `mocks/`: los datos falsos.
  - `data.ts`: los datos en bruto (usuarios, tweets).
  - `queries.ts`: consultas puras sobre esos datos («los tweets de los que sigo»...).
  - `index.ts`: lo **único** que importan los componentes (`getUser`, `getTweet`...), con el usuario actual (`edu`) ya puesto.
- `i18n/`: `es.json` (todos los textos) e `index.ts` (configura i18next).
- `styles/tokens.css`: las variables de diseño (colores, espacios, tamaños). `index.css`: el reset y los estilos globales.
- `types.ts`: los tipos `User`, `Tweet`... También sirven al backend como referencia de qué tiene que devolver.

Cada componente va con su `X.module.css` al lado.

## Cómo añadir una ruta

1. Crea la página en la carpeta de su área, por ejemplo `features/algo/AlgoPage.tsx`, y expórtala.
2. Añade una línea a `children` en `app/router.tsx`:

```tsx
{ path: "algo", element: <AlgoPage /> },
```

3. Déjala **antes** de `path: "*"`, que recoge cualquier otra dirección y enseña «no existe».
4. Enlaza a ella con `<Link to="/algo">` y **no** con `<a href>`: el `<a>` recarga toda la página y se pierde el estado de la app. Para ponerla en el menú, copia una de las entradas de `layout/Sidebar.tsx`.
5. Si la ruta lleva un parámetro (`u/:username`), léelo con `useParams()` y mira la regla del `key` más abajo.

Por qué van todas dentro de `Layout` (como `children`): así el menú y la columna derecha se quedan y solo cambia el centro.

## Cómo añadir una página «Próximamente»

Para una sección que todavía no existe (Chat, Lienzo, Ajustes...):

1. Añade el nombre de la sección en `i18n/es.json`, en `nav`: `"algo": "Algo"`.
2. Añade la ruta con `ComingSoonPage`, pasándole la **clave**:

```tsx
{ path: "algo", element: <ComingSoonPage sectionKey="nav.algo" /> },
```

Se pasa la clave y no el texto porque la tabla de rutas está fuera de cualquier componente y ahí no se puede usar `t()`; `ComingSoonPage` la traduce por dentro.

Cuando exista la página de verdad, solo hay que cambiar el `element` de esa línea.

## Textos (i18n)

- **Todo texto visible pasa por `t()`**: `const { t } = useTranslation()` y `{t("home.forYou")}`. Eso incluye los `aria-label`, los `title` y los `placeholder`, que también los leen o los ven las personas.
- **Las claves van en `i18n/es.json`**, agrupadas por área (`nav`, `home`, `tweet`...). Si necesitas un texto nuevo, añade su clave allí; nunca lo escribas directamente en el componente.
- **Los plurales usan `_one` y `_other`**: en `es.json` se escriben las dos versiones y se llama con `count`, e i18next elige según el número. Así no hace falta ningún `count === 1 ? ... : ...`.

```json
"replies_one": "{{count}} respuesta",
"replies_other": "{{count}} respuestas"
```

```tsx
t("tweet.replies", { count: tweet.replyCount })
```

- Los valores variables van entre dobles llaves (`{{name}}`) y se pasan en el segundo argumento de `t()`.
- Los identificadores del código (variables, funciones, clases) se escriben en inglés. Los textos de la interfaz, los comentarios y la documentación, en español.

Por qué tanta disciplina: con todos los textos en un archivo, traducir la app o cambiar una frase es tocar un solo sitio, y no hay que buscarlos entre los componentes.

## Estilos: tokens y CSS Modules

- Cada componente tiene su `X.module.css` y lo usa así: `import styles from "./X.module.css"` y `className={styles.nombre}`. Vite cambia los nombres de las clases al compilar, así que dos componentes pueden tener un `.title` sin pisarse.
- **Nada de colores sueltos fuera de `styles/tokens.css`.** Ni un `#1d9bf0` ni un `rgb(...)` en un componente. Los colores, los espacios (`--space-*`), los radios (`--radius-*`), los tamaños de letra (`--font-size-*`), los `z-index` y los anchos del layout salen de ahí con `var(--...)`. La excepción son los SVG de `public/mock/`.
- Por qué: si el estilo cambia, se cambia en un solo sitio. Además, los colores de `tokens.css` están elegidos para que el texto se lea bien sobre cada fondo (contraste); uno suelto se salta esa comprobación.
- Un `style={{ ... }}` en línea solo para lo que depende de cada elemento y no se puede escribir en el CSS (por ejemplo la posición y el color de cada rectángulo del mapa), y aun así usando las variables.

## De los datos falsos a la API

Hoy los componentes llaman a `mocks/index.ts` y reciben el dato **al instante**:

```tsx
const user = getUser(username)
```

Cuando llegue el backend, esas funciones (`getUser`, `getTweet`, `getFollowingFeed`...) pasarán a ser **asíncronas**: devolverán una promesa, y el dato no existe todavía cuando el componente se pinta por primera vez. Por eso los componentes tendrán que contemplar tres estados:

- **Cargando:** todavía no hay respuesta. Se enseña un aviso o un esqueleto.
- **Error:** la petición ha fallado. Se enseña un mensaje (y, si procede, un botón para reintentar).
- **Con datos:** lo que se pinta ahora.

`@tanstack/react-query` ya está instalado para esto (esta rama no lo usa, a propósito). Su `useQuery` lleva la cuenta de los tres estados:

```tsx
const { data: user, isPending, isError } = useQuery({
  queryKey: ["user", username],
  queryFn: () => getUser(username),
})
```

También habrá que añadir un `QueryClientProvider` en `main.tsx` y escribir los textos de «cargando» y «error» en `es.json`.

Lo que hoy es estado local y se pierde al recargar (me gusta, retweet, seguir, publicar un tweet) pasará a ser llamadas a la API que escriben datos; para eso react-query tiene `useMutation`. Esos sitios están en `TweetActions.tsx` (me gusta y retweet), `ProfileHeader.tsx` (seguir) y `SessionTweetsProvider.tsx` (publicar).

## Reglas que hay que respetar

Cada una de estas reglas existe por un problema real que se encontró al revisar la rama.

- **El `onClose` del `Modal` siempre pone `open` en `false`.** Con Esc, el `<dialog>` nativo se cierra solo y `Modal` avisa con `onClose`. Si el padre no baja su estado, React sigue creyendo que está abierto y el siguiente `setOpen(true)` no cambia nada: el modal ya no se podría volver a abrir.
- **Un `key` en el elemento de ruta** (`ProfileRoute` y `TweetRoute`). Al ir de `/u/juanpi` a `/u/marta` la ruta es la misma y React reutiliza el componente, con todo su estado (pestaña activa, Seguir, me gusta). Con `key={username}`, React tira el componente anterior y empieza de cero. Si añades una ruta con parámetro, haz lo mismo.
- **Un módulo de lógica no se llama igual que un componente salvo por las mayúsculas.** Es `composerRules.ts`, no `composer.ts`, junto a `Composer.tsx`. En macOS y Windows (que no distinguen mayúsculas) un `import "./composer"` puede resolver al archivo equivocado.
- **La pestaña de Inicio vive en la URL** (`/?tab=siguiendo`), no en un `useState`. Así, al abrir un tweet y volver atrás, el navegador regresa a esa dirección y se encuentra la misma pestaña. Sin parámetro, o con uno desconocido, sale «Para ti». Al cambiar de pestaña se **sustituye** la entrada del historial (`replace: true`) para no llenarlo.
- **`<ScrollRestoration />` va una sola vez, en `Layout`.** En una SPA la página no se recarga, así que sin él una página nueva se abriría con el scroll de la anterior y al volver atrás no se recuperaría la posición.
