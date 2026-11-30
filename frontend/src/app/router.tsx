import { createBrowserRouter } from "react-router"
import { HomePage } from "../features/feed/HomePage"
import { ComingSoonPage } from "./ComingSoonPage"
import { Layout } from "./Layout"
import { NotFoundPage } from "./NotFoundPage"
import { ProfilePlaceholder, SearchPlaceholder, TweetPlaceholder } from "./placeholders"

// Todas las rutas son hijas de Layout: el menú y la columna derecha se quedan
// y solo cambia lo que hay en el centro.
export const router = createBrowserRouter([
  {
    path: "/",
    element: <Layout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "u/:username", element: <ProfilePlaceholder /> },
      { path: "tweet/:id", element: <TweetPlaceholder /> },
      { path: "buscar", element: <SearchPlaceholder /> },
      { path: "chat", element: <ComingSoonPage sectionKey="nav.chat" /> },
      { path: "lienzo", element: <ComingSoonPage sectionKey="nav.canvas" /> },
      { path: "ajustes", element: <ComingSoonPage sectionKey="nav.settings" /> },
      // Cualquier otra dirección
      { path: "*", element: <NotFoundPage /> },
    ],
  },
])
