import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const put = vi.fn();
const post = vi.fn();
const push = vi.fn();

vi.mock("next-auth/react", () => ({ useSession: () => ({ status: "authenticated" }) }));
vi.mock("next/navigation", () => ({ usePathname: () => "/my-team", useRouter: () => ({ push, replace: vi.fn() }) }));
vi.mock("@/lib/frontend", () => ({
    apiFrontend: {
        get: (...a: unknown[]) => get(...a),
        put: (...a: unknown[]) => put(...a),
        post: (...a: unknown[]) => post(...a),
        delete: vi.fn(),
    },
}));

const { default: MyTeamManager } = await import("@/components/MyTeamManager");
const { default: MyTeamView } = await import("@/components/MyTeamView");
const { default: NewTeamPage } = await import("@/app/my-team/new/page");
const { default: MyTeamList } = await import("@/components/MyTeamList");

const STARTERS_CLOSED = "Los titulares están cerrados mientras se juega la Fecha 3. Vas a poder cambiarlos desde el lunes 4/9 a las 22:00.";
const STARTERS_OPEN = "Podés cambiar tus titulares hasta el sábado 23/9 a las 14:00, antes de la Fecha 6.";
const SQUAD_CLOSED = "El plantel está cerrado mientras se juega la liga. Vas a poder cambiarlo desde el miércoles 15/11 a las 00:00, en el receso.";
const SQUAD_OPEN = "Podés cambiar el plantel hasta el martes 15/8 a las 19:30. Después queda fijo mientras se juega la liga.";
const lock = (open: boolean, message: string) => ({ open, message, closes_at: null, opens_at: null });

const player = (id: number, name: string, position: string, starter = false) => ({
    _id: `m${id}`, id, name, starter, current_score: 30, games_played: 5,
    statistics: [{ games: { position }, team: { name: "Club" } }],
});

let calendar: Record<string, unknown>;

beforeEach(() => {
    calendar = { squad: lock(true, SQUAD_OPEN), starters: lock(true, STARTERS_OPEN), can_create_team: true, create_message: null };
    get.mockImplementation(async (url: string) => {
        if (url.startsWith("/my-team/calendar")) return { data: calendar };
        if (url.endsWith("/matchdays")) {
            return { data: { total: 20, matchdays: [
                { name: "Fecha 2", start: "", points: 8, players: [] },
                { name: "Fecha 1", start: "", points: 12, players: [
                    { id: 10, name: "Arquero Uno", position: "Goalkeeper", starter: true, points: 12 },
                    { id: 20, name: "Defensor Dos", position: "Defender", starter: false, points: 3 },
                ] },
            ] } };
        }
        if (url.startsWith("/my-team/teams/")) return { data: { _id: "t1", name: "Equipo de Ana" } };
        if (url.startsWith("/my-team/my-players/")) {
            return { data: [player(10, "Arquero Uno", "Goalkeeper", true), player(20, "Defensor Dos", "Defender")] };
        }
        return { data: [] };
    });
});

afterEach(() => {
    cleanup();
    vi.clearAllMocks();
});

describe("Changes and the calendar", () => {
    it("with changes open says until when, for the starters and for the squad", async () => {
        render(<MyTeamManager teamId="t1" />);
        expect(await screen.findByText(STARTERS_OPEN)).toBeDefined();
        expect(screen.getByText(SQUAD_OPEN)).toBeDefined();
        expect((await screen.findByLabelText("Defensor Dos es titular") as HTMLInputElement).disabled).toBe(false);
        // The squad lock asked for is this team's
        expect(get).toHaveBeenCalledWith("/my-team/calendar?team=t1");
    });

    it("with the squad closed the starters can still be changed", async () => {
        calendar = { ...calendar, squad: lock(false, SQUAD_CLOSED) };
        render(<MyTeamManager teamId="t1" />);
        expect(await screen.findByText(SQUAD_CLOSED)).toBeDefined();
        expect(screen.getByText("Plantel cerrado.")).toBeDefined();
        expect((await screen.findByLabelText("Defensor Dos es titular") as HTMLInputElement).disabled).toBe(false);
    });

    it("with the starters closed they cannot be changed", async () => {
        calendar = { ...calendar, starters: lock(false, STARTERS_CLOSED) };
        render(<MyTeamManager teamId="t1" />);
        expect(await screen.findByText(STARTERS_CLOSED)).toBeDefined();
        const defender = (await screen.findByLabelText("Defensor Dos es titular")) as HTMLInputElement;
        await waitFor(() => expect(defender.disabled).toBe(true));
        fireEvent.click(defender);
        expect(post).not.toHaveBeenCalled();
    });

    it("with the squad closed it cannot be saved", async () => {
        calendar = { ...calendar, squad: lock(false, SQUAD_CLOSED) };
        render(<MyTeamView teamId="t1" />);
        expect(await screen.findByText(SQUAD_CLOSED)).toBeDefined();
        const save = screen.getByRole("button", { name: "Guardar plantel" }) as HTMLButtonElement;
        expect(save.disabled).toBe(true);
    });

    it("with only the starters closed the squad can be saved", async () => {
        calendar = { ...calendar, starters: lock(false, STARTERS_CLOSED) };
        render(<MyTeamView teamId="t1" />);
        expect(await screen.findByText(STARTERS_CLOSED)).toBeDefined();
        const save = screen.getByRole("button", { name: "Guardar plantel" }) as HTMLButtonElement;
        expect(save.disabled).toBe(false);
    });

    it("an answer without the two locks is ignored", async () => {
        calendar = { changes_open: false, message: "viejo" };
        render(<MyTeamView teamId="t1" />);
        const save = await screen.findByRole("button", { name: "Guardar plantel" }) as HTMLButtonElement;
        expect(save.disabled).toBe(false);
        expect(screen.queryByText("viejo")).toBeNull();
    });
});

describe("Points by matchday", () => {
    it("shows each matchday, its starters and the total", async () => {
        render(<MyTeamManager teamId="t1" />);
        expect(await screen.findByText("Fecha 1")).toBeDefined();
        expect(screen.getByText("Fecha 2")).toBeDefined();
        expect(screen.getByText("Total del equipo:").textContent).toContain("20");
        expect(screen.getByText("Suplente: no suma")).toBeDefined();
        expect(screen.getByText("El equipo todavía no tenía jugadores cuando empezó esta fecha.")).toBeDefined();
    });
});

describe("Creating a team", () => {
    it("with the squad closed says when it opens", async () => {
        calendar = { ...calendar, can_create_team: false,
            create_message: "Los equipos nuevos se crean cuando el plantel está abierto. Vas a poder desde el miércoles 15/11 a las 00:00." };
        render(<NewTeamPage />);
        expect(await screen.findByText(/Vas a poder desde el miércoles 15\/11/)).toBeDefined();
        expect(screen.queryByRole("button", { name: /guardar|crear/i })).toBeNull();
    });

    it("shows the server's reason if it refuses", async () => {
        post.mockRejectedValue({ response: { status: 423, data: { detail: "Ahora se está jugando la Fecha 3." } } });
        render(<NewTeamPage />);
        const name = await screen.findByLabelText(/nombre/i);
        fireEvent.change(name, { target: { value: "Mi equipo" } });
        fireEvent.submit(name.closest("form")!);
        expect(await screen.findByText("Ahora se está jugando la Fecha 3.")).toBeDefined();
        expect(push).not.toHaveBeenCalled();
    });
});

describe("My teams", () => {
    it("shows each team's total", async () => {
        get.mockImplementation(async (url: string) =>
            url === "/my-team/teams"
                ? { data: [{ _id: "t1", name: "Equipo de Ana", active: true, points: 97.6 }, { _id: "t2", name: "Nuevo", active: true }] }
                : { data: [] });
        render(<MyTeamList />);
        const ana = (await screen.findByText("Equipo de Ana")).closest("li")!;
        expect(ana.textContent).toContain("Puntos: 97,6");
        expect(screen.getByText("Nuevo").closest("li")!.textContent).toContain("Puntos: 0");
    });
});
