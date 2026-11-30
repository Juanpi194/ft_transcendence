// Tipos compartidos por toda la app. Los datos de prueba (src/mocks) y, más
// adelante, la respuesta del backend tienen que cumplir estas formas.

export type User = {
  id: string
  username: string // sin @, en minúsculas
  displayName: string
  avatarUrl?: string
  bannerUrl?: string
  bio: string
  campus: string
  joinedAt: string // ISO 8601
  followersCount: number
  followingCount: number
}

export type Tweet = {
  id: string
  author: User
  text: string
  imageUrl?: string
  createdAt: string // ISO 8601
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
