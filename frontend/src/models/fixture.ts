export interface Fixture {
    _id: string;
    fixture: FixtureDetails;
    league: FixtureLeague;
    teams: FixtureTeams;
    goals: FixtureGoals;
    score: FixtureScore;
    players_statistics: Array<FixturePlayerStatistics>;
}

export interface FixtureDetails {
    id: number;
    referee: string;
    timezone: string;
    date: string;
    timestamp: number;
    periods: {
        first: number;
        second: number;
    };
    venue: {
        id: number;
        name: string;
        city: string;
    };
    status: {
        long: string;
        short: string;
        elapsed: number;
        extra: null | any;
    };
}

export interface FixtureLeague {
    id: number;
    name: string;
    country: string;
    logo: string;
    flag: string;
    season: number;
    round: string;
    standings: boolean;
}

export interface FixtureTeams {
    home: {
        id: number;
        name: string;
        logo: string;
        winner: boolean;
    };
    away: {
        id: number;
        name: string;
        logo: string;
        winner: boolean;
    };
}

export interface FixtureGoals {
    home: number;
    away: number;
}

export interface FixtureScore {
    halftime: {
        home: number;
        away: number;
    };
    fulltime: {
        home: number;
        away: number;
    };
    extratime: {
        home: null | number;
        away: null | number;
    };
    penalty: {
        home: null | number;
        away: null | number;
    };
}

export interface FixturePlayerStatistics {
    team: {
        id: number;
        name: string;
        logo: string;
        update: string;
    };
    players: Array<{
        player: {
            id: number;
            name: string;
            photo: string;
        };
        statistics: Array<{
            games: {
                minutes: number | null;
                number: number;
                position: string;
                rating: number | null;
                captain: boolean;
                substitute: boolean;
            };
            offsides: number | null;
            shots: {
                total: number | null;
                on: number | null;
            };
            goals: {
                total: number | null;
                conceded: number | null;
                assists: number | null;
                saves: number | null;
            };
            passes: {
                total: number | null;
                key: number | null;
                accuracy: string | null;
            };
            tackles: {
                total: number | null;
                blocks: number | null;
                interceptions: number | null;
            };
            duels: {
                total: number | null;
                won: number | null;
            };
            dribbles: {
                attempts: number | null;
                success: number | null;
                past: number | null;
            };
            fouls: {
                drawn: number | null;
                committed: number | null;
            };
            cards: {
                yellow: number;
                red: number;
            };
            penalty: {
                won: number | null;
                commited: number | null;
                scored: number;
                missed: number;
                saved: number | null;
            };
        }>;
    }>;
}

export const FixtureStatus: Record<string, { long: string; type: string; description: string }> = {
    TBD: { long: "Time To Be Defined", type: "Scheduled", description: "Scheduled but date and time are not known" },
    NS: { long: "Not Started", type: "Scheduled", description: "" },
    "1H": { long: "First Half, Kick Off", type: "In Play", description: "First half in play" },
    HT: { long: "Halftime", type: "In Play", description: "Finished in the regular time" },
    "2H": { long: "Second Half, 2nd Half Started", type: "In Play", description: "Second half in play" },
    ET: { long: "Extra Time", type: "In Play", description: "Extra time in play" },
    BT: { long: "Break Time", type: "In Play", description: "Break during extra time" },
    P: { long: "Penalty In Progress", type: "In Play", description: "Penalty played after extra time" },
    SUSP: { long: "Match Suspended", type: "In Play", description: "Suspended by referee's decision, may be rescheduled another day" },
    INT: { long: "Match Interrupted", type: "In Play", description: "Interrupted by referee's decision, should resume in a few minutes" },
    FT: { long: "Match Finished", type: "Finished", description: "Finished in the regular time" },
    AET: { long: "Match Finished", type: "Finished", description: "Finished after extra time without going to the penalty shootout" },
    PEN: { long: "Match Finished", type: "Finished", description: "Finished after the penalty shootout" },
    PST: { long: "Match Postponed", type: "Postponed", description: "Postponed to another day, once the new date and time is known the status will change to Not Started" },
    CANC: { long: "Match Cancelled", type: "Cancelled", description: "Cancelled, match will not be played" },
    ABD: { long: "Match Abandoned", type: "Abandoned", description: "Abandoned for various reasons (Bad Weather, Safety, Floodlights, Playing Staff Or Referees), Can be rescheduled or not, it depends on the competition" },
    AWD: { long: "Technical Loss", type: "Not Played", description: "" },
    WO: { long: "WalkOver", type: "Not Played", description: "Victory by forfeit or absence of competitor" },
    LIVE: { long: "In Progress", type: "In Play", description: "Used in very rare cases. It indicates a fixture in progress but the data indicating the half-time or elapsed time are not available" },
};
