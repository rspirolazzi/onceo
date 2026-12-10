export type Player = {
    _id: string;
    id: number;
    name: string;
    firstname: string;
    lastname: string;
    age: number;
    birth: PlayerBirth;
    nationality: string;
    height: string;
    weight: string;
    injured: boolean;
    photo: string;
    team_id: number;
    statistics: Array<PlayerStatistics>;
    starter: boolean; // is starter
    current_fixture_id?: number
    current_score?: number
    games_played?: number
};

export type PlayerBirth = {
    date: string;
    place: string;
    country: string;
};

export type PlayerStatistics = {
    team: PlayerTeam;
    league: PlayerLeague;
    games: PlayerGames;
    substitutes: PlayerSubstitutes;
    shots: PlayerShots;
    goals: PlayerGoals;
    passes: PlayerPasses;
    tackles: PlayerTackles;
    duels: PlayerDuels;
    dribbles: PlayerDribbles;
    fouls: PlayerFouls;
    cards: PlayerCards;
    penalty: PlayerPenalty;
};

export type PlayerTeam = {
    id: number;
    name: string;
    logo: string;
};

export type PlayerLeague = {
    id: number | null;
    name: string;
    country: string | null;
    logo: string | null;
    flag: string | null;
    season: number;
};

export type PlayerGames = {
    appearences: number;
    lineups: number;
    minutes: number;
    number: number | null;
    position: string;
    rating: string | null;
    captain: boolean;
};

export type PlayerSubstitutes = {
    in: number;
    out: number;
    bench: number;
};

export type PlayerShots = {
    total: number | null;
    on: number | null;
};

export type PlayerGoals = {
    total: number;
    conceded: number | null;
    assists: number | null;
    saves: number | null;
};

export type PlayerPasses = {
    total: number | null;
    key: number | null;
    accuracy: number | null;
};

export type PlayerTackles = {
    total: number | null;
    blocks: number | null;
    interceptions: number | null;
};

export type PlayerDuels = {
    total: number | null;
    won: number | null;
};

export type PlayerDribbles = {
    attempts: number | null;
    success: number | null;
    past: number | null;
};

export type PlayerFouls = {
    drawn: number | null;
    committed: number | null;
};

export type PlayerCards = {
    yellow: number;
    yellowred: number;
    red: number;
};

export type PlayerPenalty = {
    won: number | null;
    commited: number | null;
    scored: number | null;
    missed: number | null;
    saved: number | null;
};
