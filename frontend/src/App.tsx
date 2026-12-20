import './App.css'

type Game = {
	name: string
	players: string
	description: string
}

const GAMES: Game[] = [
	{
		name: "Ajedrez",
		players: "2 jugadores",
		description: "Contra otro estudiante o contra la IA.",
	},
	{
		name: "Parchís",
		players: "De 2 a 4 jugadores",
		description: "Una ficha por coalición.",
	},
]

function App() {
	return (
		<main className="home">
			<h1>42 Games</h1>
			<ul className="game-list">
				{GAMES.map((game) => (
					<li key={game.name} className="game-card">
						<h2>{game.name}</h2>
						<p className="game-players">{game.players}</p>
						<p>{game.description}</p>
						<span className="game-status">Próximamente</span>
					</li>
				))}
			</ul>
		</main>
	)
}

export default App
