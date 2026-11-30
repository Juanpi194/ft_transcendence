import type { MockData } from "./queries"

// Datos falsos con los que funciona la app hasta que exista el backend.
// Las fechas se calculan al cargar el módulo (hace N minutos) para que los
// tweets siempre parezcan recientes: "Para ti" solo enseña las últimas 24 h
// y, con fechas fijas, la lista estaría vacía al cabo de un día.
// Se reparten entre hace 5 minutos y hace unas 46 horas (siempre menos de 48 h).
function minutesAgo(n: number): string {
  return new Date(Date.now() - n * 60_000).toISOString()
}

// Reglas para tocar estos datos sin romper nada (las vigila data.test.ts):
// - los contadores (me gusta, respuestas, retweets) incluyen lo que sale en
//   `likes`, `retweets` y en las respuestas de más abajo, y `interactionsLastHour`
//   nunca supera el total de interacciones;
// - una respuesta o un retweet son posteriores al tweet original.
export const data: MockData = {
  users: [
    {
      id: "u1",
      username: "edu",
      displayName: "Edu",
      avatarUrl: "/mock/avatar-edu.svg",
      bannerUrl: "/mock/banner-edu.svg",
      bio: "Aprendiendo React a base de errores. ft_transcendence en curso.",
      campus: "42 Madrid",
      joinedAt: "2025-09-01T09:00:00.000Z",
      followersCount: 34,
      followingCount: 61,
    },
    {
      id: "u2",
      username: "juanpi",
      displayName: "Juan Pablo",
      avatarUrl: "/mock/avatar-juanpi.svg",
      bannerUrl: "/mock/banner-juanpi.svg",
      bio: "Backend con FastAPI. Café, tests y poco sueño.",
      campus: "42 Madrid",
      joinedAt: "2025-02-17T10:30:00.000Z",
      followersCount: 210,
      followingCount: 88,
    },
    {
      id: "u3",
      username: "marta",
      displayName: "Marta",
      avatarUrl: "/mock/avatar-marta.svg",
      bannerUrl: "/mock/banner-marta.svg",
      bio: "Dibujo píxeles mientras compila. Lienzo colaborativo, ¡a pintar!",
      campus: "42 Barcelona",
      joinedAt: "2025-01-08T08:15:00.000Z",
      followersCount: 180,
      followingCount: 120,
    },
    {
      id: "u4",
      username: "bocal",
      displayName: "Bocal 42",
      bio: "Cuenta oficial del staff. Avisos del clúster, de la piscina y de los exámenes.",
      campus: "42 Madrid",
      joinedAt: "2024-09-02T07:00:00.000Z",
      followersCount: 540,
      followingCount: 3,
    },
    {
      id: "u5",
      username: "ana",
      displayName: "Ana",
      bio: "Reviso Makefiles por vicio. Evaluadora oficial de libft.",
      campus: "42 Málaga",
      joinedAt: "2025-03-24T12:00:00.000Z",
      followersCount: 95,
      followingCount: 77,
    },
    {
      id: "u6",
      username: "leo",
      displayName: "Leo",
      bio: "Exam 05 superado a la tercera. A por el siguiente.",
      campus: "42 Urduliz",
      joinedAt: "2025-05-12T09:45:00.000Z",
      followersCount: 70,
      followingCount: 64,
    },
    {
      id: "u7",
      username: "sara",
      displayName: "Sara",
      bio: "La Norminette y yo no nos entendemos.",
      campus: "42 Barcelona",
      joinedAt: "2025-04-07T11:20:00.000Z",
      followersCount: 64,
      followingCount: 58,
    },
    {
      id: "u8",
      username: "dani",
      displayName: "Dani",
      bio: "Cafetería, petanca y poco más.",
      campus: "42 Málaga",
      joinedAt: "2025-06-30T16:00:00.000Z",
      followersCount: 58,
      followingCount: 49,
    },
    {
      id: "u9",
      username: "irene",
      displayName: "Irene",
      bio: "Buscando equipo para ft_irc.",
      campus: "42 Madrid",
      joinedAt: "2025-07-14T10:00:00.000Z",
      followersCount: 52,
      followingCount: 40,
    },
    {
      id: "u10",
      username: "pablo",
      displayName: "Pablo",
      bio: "Valgrind me persigue en sueños.",
      campus: "42 Urduliz",
      joinedAt: "2025-08-04T09:30:00.000Z",
      followersCount: 47,
      followingCount: 52,
    },
    {
      id: "u11",
      username: "lucia",
      displayName: "Lucía",
      bio: "Petanca los miércoles. Código el resto de la semana.",
      campus: "42 Barcelona",
      joinedAt: "2025-08-25T13:10:00.000Z",
      followersCount: 41,
      followingCount: 35,
    },
    {
      id: "u12",
      username: "nico",
      displayName: "Nico",
      bio: "Mi primer push a main fue ayer.",
      campus: "42 Madrid",
      joinedAt: "2025-09-15T08:00:00.000Z",
      followersCount: 36,
      followingCount: 41,
    },
    {
      id: "u13",
      username: "carla",
      displayName: "Carla",
      bio: "Café y a por el día.",
      campus: "42 Málaga",
      joinedAt: "2025-10-06T10:40:00.000Z",
      followersCount: 29,
      followingCount: 33,
    },
    {
      id: "u14",
      username: "hugo",
      displayName: "Hugo",
      bio: "Tests en verde o no me voy a casa.",
      campus: "42 Urduliz",
      joinedAt: "2025-10-20T15:25:00.000Z",
      followersCount: 33,
      followingCount: 30,
    },
    {
      id: "u15",
      username: "alba",
      displayName: "Alba",
      bio: "Recién llegada a la piscina.",
      campus: "42 Málaga",
      joinedAt: "2026-09-07T09:00:00.000Z",
      followersCount: 22,
      followingCount: 27,
    },
    {
      id: "u16",
      username: "raul",
      displayName: "Raúl",
      bio: "Siempre con alguna duda sobre los horarios.",
      campus: "42 Barcelona",
      joinedAt: "2025-11-03T12:30:00.000Z",
      followersCount: 18,
      followingCount: 22,
    },
    {
      id: "u17",
      username: "eva",
      displayName: "Eva",
      bio: "Cinturón negro en olvidar el portátil.",
      campus: "42 Urduliz",
      joinedAt: "2026-01-12T10:15:00.000Z",
      followersCount: 25,
      followingCount: 31,
    },
    {
      id: "u18",
      username: "omar",
      displayName: "Omar",
      bio: "Siempre busco un cargador USB-C.",
      campus: "42 Madrid",
      joinedAt: "2026-02-09T14:00:00.000Z",
      followersCount: 15,
      followingCount: 19,
    },
  ],

  tweets: [
    // --- Últimas 24 h, los de la columna "Para ti" (t1 a t24) ---
    // Interacciones totales: t1 412, t2 260, t3 198, t4 140, t5 121, t6 96...
    {
      id: "t1", author: "marta", text: "Mirad lo que hemos pintado en el lienzo esta noche 👀",
      imageUrl: "/mock/tweet-lienzo.svg", createdAt: minutesAgo(35),
      likeCount: 290, replyCount: 52, retweetCount: 70, interactionsLastHour: 22,
    },
    {
      id: "t2", author: "juanpi", text: "El backend ya devuelve usuarios. Los tweets, para la semana que viene. Igual.",
      createdAt: minutesAgo(12),
      likeCount: 170, replyCount: 38, retweetCount: 52, interactionsLastHour: 60,
    },
    {
      id: "t3", author: "bocal", text: "Recordatorio: el clúster cierra el domingo por mantenimiento.",
      createdAt: minutesAgo(95),
      likeCount: 80, replyCount: 6, retweetCount: 112, interactionsLastHour: 8,
    },
    {
      id: "t4", author: "ana", text: "¿Alguien para revisar el Makefile de transcendence?",
      createdAt: minutesAgo(20),
      likeCount: 70, replyCount: 31, retweetCount: 39, interactionsLastHour: 45,
    },
    {
      id: "t5", author: "leo", text: "He aprobado el exam 05 a la tercera 🎉",
      imageUrl: "/mock/tweet-exam.svg", createdAt: minutesAgo(150),
      likeCount: 88, replyCount: 18, retweetCount: 15, interactionsLastHour: 6,
    },
    {
      id: "t6", author: "edu", text: "Primer componente de React y ya me odio un poco",
      createdAt: minutesAgo(8),
      likeCount: 50, replyCount: 22, retweetCount: 24, interactionsLastHour: 40,
    },
    {
      id: "t7", author: "sara", text: "Norminette, ¿por qué me haces esto?",
      createdAt: minutesAgo(210),
      likeCount: 52, replyCount: 14, retweetCount: 8, interactionsLastHour: 3,
    },
    {
      id: "t8", author: "dani", text: "Pizza en la cafetería a las 20h",
      imageUrl: "/mock/tweet-pizza.svg", createdAt: minutesAgo(300),
      likeCount: 40, replyCount: 9, retweetCount: 12, interactionsLastHour: 2,
    },
    {
      id: "t9", author: "irene", text: "Busco grupo para ft_irc",
      createdAt: minutesAgo(340),
      likeCount: 30, replyCount: 12, retweetCount: 6, interactionsLastHour: 0,
    },
    {
      id: "t10", author: "pablo", text: "Valgrind dice que todo bien. No me lo creo.",
      createdAt: minutesAgo(420),
      likeCount: 25, replyCount: 10, retweetCount: 4, interactionsLastHour: 0,
    },
    {
      id: "t11", author: "lucia", text: "¿Petanca mañana?",
      createdAt: minutesAgo(480),
      likeCount: 22, replyCount: 5, retweetCount: 4, interactionsLastHour: 0,
    },
    {
      id: "t12", author: "nico", text: "Mi primer push a main sin romper nada",
      createdAt: minutesAgo(540),
      likeCount: 20, replyCount: 3, retweetCount: 2, interactionsLastHour: 0,
    },
    {
      id: "t13", author: "carla", text: "Café y a por el día",
      createdAt: minutesAgo(600),
      likeCount: 14, replyCount: 3, retweetCount: 2, interactionsLastHour: 1,
    },
    {
      id: "t14", author: "hugo", text: "Tests en verde por fin",
      createdAt: minutesAgo(25),
      likeCount: 9, replyCount: 2, retweetCount: 4, interactionsLastHour: 12,
    },
    {
      id: "t15", author: "alba", text: "Hola, soy nueva en la piscina 👋",
      createdAt: minutesAgo(700),
      likeCount: 8, replyCount: 2, retweetCount: 1, interactionsLastHour: 0,
    },
    {
      id: "t16", author: "raul", text: "¿Alguien sabe si abren el sábado?",
      createdAt: minutesAgo(780),
      likeCount: 6, replyCount: 1, retweetCount: 1, interactionsLastHour: 0,
    },
    {
      id: "t17", author: "eva", text: "Me he dejado el portátil en el clúster",
      createdAt: minutesAgo(860),
      likeCount: 4, replyCount: 1, retweetCount: 1, interactionsLastHour: 0,
    },
    {
      id: "t18", author: "omar", text: "¿Quién tiene un cargador USB-C?",
      createdAt: minutesAgo(6),
      likeCount: 3, replyCount: 0, retweetCount: 1, interactionsLastHour: 4,
    },
    {
      id: "t19", author: "edu", text: "Acabo de descubrir que useState no actualiza el valor al momento. Mi cabeza.",
      createdAt: minutesAgo(240),
      likeCount: 9, replyCount: 3, retweetCount: 2, interactionsLastHour: 0,
    },
    {
      id: "t20", author: "bocal", text: "El Wi-Fi del campus va lento otra vez. Estamos en ello.",
      createdAt: minutesAgo(380),
      likeCount: 20, replyCount: 8, retweetCount: 5, interactionsLastHour: 0,
    },
    {
      id: "t21", author: "marta", text: "Idea: un modo oscuro para el lienzo 🌙",
      createdAt: minutesAgo(160),
      likeCount: 18, replyCount: 6, retweetCount: 2, interactionsLastHour: 2,
    },
    {
      id: "t22", author: "juanpi", text: "Docker Compose levantado a la primera. Algo va a salir mal.",
      createdAt: minutesAgo(230),
      likeCount: 40, replyCount: 12, retweetCount: 6, interactionsLastHour: 0,
    },
    // Sin ninguna interacción (de momento).
    {
      id: "t23", author: "carla", text: "Buenos días, clúster.",
      createdAt: minutesAgo(55),
      likeCount: 0, replyCount: 0, retweetCount: 0, interactionsLastHour: 0,
    },
    {
      id: "t24", author: "raul", text: "Probando si esto funciona 🙃",
      createdAt: minutesAgo(250),
      likeCount: 0, replyCount: 0, retweetCount: 0, interactionsLastHour: 0,
    },

    // --- De hace entre 26 y 46 horas: no salen en "Para ti" (t25 a t33) ---
    {
      id: "t25", author: "marta", text: "Primer pixel puesto en el lienzo. Ya no hay vuelta atrás.",
      imageUrl: "/mock/tweet-lienzo.svg", createdAt: minutesAgo(1560),
      likeCount: 60, replyCount: 15, retweetCount: 10, interactionsLastHour: 0,
    },
    {
      id: "t26", author: "juanpi", text: "Docker no arranca y no sé por qué. Reiniciando todo.",
      createdAt: minutesAgo(1700),
      likeCount: 41, replyCount: 25, retweetCount: 11, interactionsLastHour: 0,
    },
    {
      id: "t27", author: "ana", text: "Evaluación de libft: 3 horas. Ha merecido la pena.",
      createdAt: minutesAgo(1800),
      likeCount: 30, replyCount: 14, retweetCount: 8, interactionsLastHour: 0,
    },
    {
      id: "t28", author: "bocal", text: "Mañana hay charla sobre ciberseguridad en el auditorio a las 18h.",
      createdAt: minutesAgo(2000),
      likeCount: 55, replyCount: 10, retweetCount: 75, interactionsLastHour: 0,
    },
    {
      id: "t29", author: "sara", text: "Hoy el café de la máquina sabe a Norminette.",
      createdAt: minutesAgo(2100),
      likeCount: 5, replyCount: 3, retweetCount: 1, interactionsLastHour: 0,
    },
    {
      id: "t30", author: "edu", text: "Voy a aprender React. ¿Qué podría salir mal?",
      createdAt: minutesAgo(2200),
      likeCount: 30, replyCount: 10, retweetCount: 4, interactionsLastHour: 0,
    },
    {
      id: "t31", author: "pablo", text: "Buenas noches a todos los que siguen en el clúster.",
      createdAt: minutesAgo(2500),
      likeCount: 0, replyCount: 0, retweetCount: 0, interactionsLastHour: 0,
    },
    {
      id: "t32", author: "lucia", text: "¿Alguien me deja un cable HDMI?",
      createdAt: minutesAgo(2700),
      likeCount: 2, replyCount: 1, retweetCount: 0, interactionsLastHour: 0,
    },
    {
      id: "t33", author: "omar", text: "Mi portátil se ha quedado sin batería justo antes de la evaluación.",
      createdAt: minutesAgo(2780),
      likeCount: 7, replyCount: 2, retweetCount: 1, interactionsLastHour: 0,
    },

    // --- Respuestas (t34 a t44): no salen en los feeds, solo en la página del tweet ---
    {
      id: "t34", author: "ana", text: "¡Qué bueno! ¿Cuántos píxeles habéis puesto?", replyToId: "t1",
      createdAt: minutesAgo(28),
      likeCount: 12, replyCount: 0, retweetCount: 0, interactionsLastHour: 6,
    },
    {
      id: "t35", author: "juanpi", text: "El del fondo a la derecha es mío 😎", replyToId: "t1",
      createdAt: minutesAgo(20),
      likeCount: 9, replyCount: 1, retweetCount: 0, interactionsLastHour: 4,
    },
    {
      id: "t36", author: "edu", text: "Esto va directo a mi fondo de pantalla", replyToId: "t1",
      createdAt: minutesAgo(10),
      likeCount: 5, replyCount: 0, retweetCount: 0, interactionsLastHour: 2,
    },
    {
      id: "t37", author: "edu", text: "Eso mismo dijiste de los usuarios 😅", replyToId: "t2",
      createdAt: minutesAgo(7),
      likeCount: 14, replyCount: 2, retweetCount: 1, interactionsLastHour: 8,
    },
    {
      id: "t38", author: "ana", text: "Igual = la semana que viene, pero de verdad.", replyToId: "t2",
      createdAt: minutesAgo(9),
      likeCount: 11, replyCount: 0, retweetCount: 0, interactionsLastHour: 5,
    },
    {
      id: "t39", author: "leo", text: "Yo te lo miro, pásame el repo.", replyToId: "t4",
      createdAt: minutesAgo(15),
      likeCount: 6, replyCount: 1, retweetCount: 0, interactionsLastHour: 3,
    },
    {
      id: "t40", author: "edu", text: "Yo también me apunto, el mío no compila ni a tiros.", replyToId: "t4",
      createdAt: minutesAgo(12),
      likeCount: 3, replyCount: 0, retweetCount: 0, interactionsLastHour: 1,
    },
    {
      id: "t41", author: "sara", text: "Eso mismo me pasó a mí. Dale un par de semanas.", replyToId: "t6",
      createdAt: minutesAgo(6),
      likeCount: 8, replyCount: 1, retweetCount: 0, interactionsLastHour: 4,
    },
    {
      id: "t42", author: "juanpi", text: "Espera a llegar a useEffect 😈", replyToId: "t6",
      createdAt: minutesAgo(5),
      likeCount: 10, replyCount: 0, retweetCount: 1, interactionsLastHour: 6,
    },
    {
      id: "t43", author: "dani", text: "¡Enhorabuena! Ahora toca invitar a una pizza.", replyToId: "t5",
      createdAt: minutesAgo(140),
      likeCount: 5, replyCount: 0, retweetCount: 0, interactionsLastHour: 0,
    },
    {
      id: "t44", author: "ana", text: "Spoiler: el estado se complica bastante.", replyToId: "t30",
      createdAt: minutesAgo(2000),
      likeCount: 4, replyCount: 0, retweetCount: 0, interactionsLastHour: 0,
    },
  ],

  follows: [
    // edu sigue a 8 personas (hay 9 sin seguir, de ahí salen las sugerencias)
    { follower: "edu", followee: "juanpi" },
    { follower: "edu", followee: "marta" },
    { follower: "edu", followee: "bocal" },
    { follower: "edu", followee: "ana" },
    { follower: "edu", followee: "leo" },
    { follower: "edu", followee: "sara" },
    { follower: "edu", followee: "dani" },
    { follower: "edu", followee: "hugo" },
    // algunos seguidores de edu
    { follower: "ana", followee: "edu" },
    { follower: "juanpi", followee: "edu" },
    { follower: "marta", followee: "edu" },
    { follower: "leo", followee: "edu" },
    { follower: "sara", followee: "edu" },
    { follower: "hugo", followee: "edu" },
    // el resto de la red
    { follower: "juanpi", followee: "marta" },
    { follower: "marta", followee: "juanpi" },
    { follower: "ana", followee: "juanpi" },
    { follower: "leo", followee: "ana" },
    { follower: "irene", followee: "ana" },
    { follower: "pablo", followee: "bocal" },
    { follower: "lucia", followee: "bocal" },
    { follower: "nico", followee: "bocal" },
    { follower: "raul", followee: "bocal" },
    { follower: "carla", followee: "dani" },
    { follower: "dani", followee: "lucia" },
  ],

  likes: [
    // edu
    { username: "edu", tweetId: "t1" },
    { username: "edu", tweetId: "t3" },
    { username: "edu", tweetId: "t5" },
    { username: "edu", tweetId: "t14" },
    { username: "edu", tweetId: "t25" },
    // los demás
    { username: "juanpi", tweetId: "t1" },
    { username: "juanpi", tweetId: "t6" },
    { username: "juanpi", tweetId: "t14" },
    { username: "marta", tweetId: "t2" },
    { username: "marta", tweetId: "t8" },
    { username: "ana", tweetId: "t5" },
    { username: "ana", tweetId: "t6" },
    { username: "ana", tweetId: "t30" },
    { username: "leo", tweetId: "t4" },
    { username: "leo", tweetId: "t7" },
    { username: "sara", tweetId: "t6" },
    { username: "hugo", tweetId: "t2" },
    { username: "omar", tweetId: "t2" },
  ],

  retweets: [
    { by: "edu", tweetId: "t1", at: minutesAgo(25) },
    { by: "edu", tweetId: "t28", at: minutesAgo(900) },
    { by: "juanpi", tweetId: "t3", at: minutesAgo(60) },
    { by: "marta", tweetId: "t8", at: minutesAgo(200) },
    { by: "ana", tweetId: "t5", at: minutesAgo(100) },
    { by: "leo", tweetId: "t2", at: minutesAgo(4) },
    { by: "sara", tweetId: "t14", at: minutesAgo(15) },
    { by: "hugo", tweetId: "t4", at: minutesAgo(10) },
    { by: "dani", tweetId: "t6", at: minutesAgo(3) },
  ],
}
