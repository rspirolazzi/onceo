import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import TeamsList from "@/components/TeamsList";
import PlayersList from "@/components/PlayersList";
import PlayerStatistics from "@/components/PlayerStatistics";
import FixtureList from "@/components/FixtureList";
import MyTeamPlayerSelect from "@/components/MyTeamPlayerSelect";
import MyTeamManager from "@/components/MyTeamManager";

// Screens never request images from the data provider (constitution VIII), even if old data
// still has them. The sample data is used, with the images the provider used to send added back.
const IMAGE = "https://media.api-sports.io/football/x.png";
const DUMMY = resolve(process.cwd(), "../microservices/fetch_rapidapi/dummy");
const dummy = (name: string) =>
    JSON.parse(readFileSync(resolve(DUMMY, `${name}.json`), "utf-8"));

const withImages = (stat: any) => ({
    ...stat,
    team: { ...stat.team, logo: IMAGE },
    league: { ...stat.league, logo: IMAGE, flag: IMAGE },
});
const player = (raw: any, extra = {}) => ({
    _id: `p${raw.player.id}`, ...raw.player, photo: IMAGE, injured: true, team_id: 434,
    statistics: raw.statistics.map(withImages), ...extra,
});

const rawTeams = dummy("teams");
const teams = rawTeams.map((t: any) => ({ _id: `t${t.team.id}`, ...t.team, logo: IMAGE, venue: { ...t.venue, image: IMAGE } }));
const players = dummy("players_434").slice(0, 4).map((raw: any) => player(raw, { current_score: 10, games_played: 2 }));
const rawFixture = dummy("fixtures").find((f: any) => f.league.round.endsWith(" 1"));
const statistics = dummy(`fixtures_players_statistics_${rawFixture.fixture.id}`).map((side: any) => ({
    team: { ...side.team, logo: IMAGE },
    players: side.players.map((p: any) => ({ ...p, player: { ...p.player, photo: IMAGE } })),
}));
const fixture = {
    _id: "f1", ...rawFixture,
    league: { ...rawFixture.league, logo: IMAGE, flag: IMAGE },
    teams: { home: { ...rawFixture.teams.home, logo: IMAGE }, away: { ...rawFixture.teams.away, logo: IMAGE } },
    players_statistics: statistics,
};

const responses: Record<string, unknown> = {
    "/league/teams": teams,
    "/league/teams/434/players": players,
    [`/league/players/${players[0].id}`]: players[0],
    "/league/fixtures/2023": [fixture],
    "/my-team/teams/m1": { _id: "m1", name: "Mi once" },
    "/my-team/my-players/my-team/m1": players,
    "/my-team/players": players,
};

vi.mock("@/lib/frontend", () => ({
    apiFrontend: {
        get: vi.fn(async (url: string) => {
            if (!(url in responses)) throw new Error(`Unexpected request: ${url}`);
            return { data: responses[url] };
        }),
        post: vi.fn(async () => ({ data: {} })),
        put: vi.fn(async () => ({ data: {} })),
        delete: vi.fn(async () => ({ data: {} })),
    },
}));

const externalImages = () =>
    Array.from(document.querySelectorAll("img, image, source"))
        .map((element) => element.getAttribute("src") ?? element.getAttribute("href") ?? "")
        .filter((src) => /^(https?:)?\/\//.test(src));

beforeEach(() => vi.spyOn(console, "error").mockImplementation(() => {}));

afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
});

describe("screens without third-party images", () => {
    it("TeamsList shows each club by its abbreviation", async () => {
        render(<TeamsList />);
        expect((await screen.findAllByText("GIM")).length).toBeGreaterThan(0);
        expect(screen.getByRole("link", { name: /Gimnasia L\.P\./ })).toBeDefined();
        expect(externalImages()).toEqual([]);
    });

    it("PlayersList shows no photo and no injury status", async () => {
        render(<PlayersList teamId="434" />);
        expect(await screen.findByRole("link", { name: `${players[0].firstname} ${players[0].lastname}` })).toBeDefined();
        expect(externalImages()).toEqual([]);
        expect(screen.queryByText(/Lesionado|Disponible/)).toBeNull();
        expect(screen.queryByRole("columnheader", { name: /Estado|Foto/ })).toBeNull();
    });

    it("PlayerStatistics shows no photo or league logo", async () => {
        render(<PlayerStatistics playerId={String(players[0].id)} />);
        expect(await screen.findByRole("heading", { level: 1, name: new RegExp(players[0].lastname) })).toBeDefined();
        expect(externalImages()).toEqual([]);
    });

    it("FixtureList names both clubs without their crests", async () => {
        render(<FixtureList season="2023" />);
        // The card shows each club's abbreviation, with its full name for screen readers
        for (const team of [rawFixture.teams.home, rawFixture.teams.away]) {
            expect(await screen.findByTitle(team.name)).toBeDefined();
        }
        expect(externalImages()).toEqual([]);
    });

    it("MyTeamPlayerSelect and the player picker show no photos", async () => {
        render(<MyTeamPlayerSelect teamId="m1" onChange={() => {}} />);
        expect(await screen.findByText(players[0].name)).toBeDefined();
        fireEvent.click(screen.getAllByRole("button", { name: /Agregar/ })[0]);
        expect((await screen.findAllByText(players[1].name)).length).toBeGreaterThan(0);
        expect(externalImages()).toEqual([]);
    });

    it("MyTeamManager shows the table and the pitch without photos", async () => {
        render(<MyTeamManager teamId="m1" />);
        expect((await screen.findAllByText(players[0].name)).length).toBeGreaterThan(0);
        expect(externalImages()).toEqual([]);
    });
});
