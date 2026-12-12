import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const put = vi.fn();
const post = vi.fn();
const push = vi.fn();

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

const CLOSED = "Los cambios están cerrados mientras se juega la Fecha 3. Vas a poder hacerlos desde el lunes 4/9 a las 22:00.";
const OPEN = "Podés hacer cambios hasta el sábado 23/9 a las 16:00, cuando empieza la Fecha 6.";

const player = (id: number, name: string, position: string, starter = false) => ({
    _id: `m${id}`, id, name, starter, current_score: 30, games_played: 5,
    statistics: [{ games: { position }, team: { name: "Club" } }],
});

let calendar: Record<string, unknown>;

beforeEach(() => {
    calendar = { changes_open: true, message: OPEN, can_create_team: true, create_message: null };
    get.mockImplementation(async (url: string) => {
        if (url === "/my-team/calendar") return { data: calendar };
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
    it("with changes open says until when", async () => {
        render(<MyTeamManager teamId="t1" />);
        expect(await screen.findByText(OPEN)).toBeDefined();
        expect((await screen.findByLabelText("Defensor Dos es titular") as HTMLInputElement).disabled).toBe(false);
    });

    it("with changes closed the starters cannot be changed", async () => {
        calendar = { ...calendar, changes_open: false, message: CLOSED };
        render(<MyTeamManager teamId="t1" />);
        expect(await screen.findByText(CLOSED)).toBeDefined();
        const defender = (await screen.findByLabelText("Defensor Dos es titular")) as HTMLInputElement;
        await waitFor(() => expect(defender.disabled).toBe(true));
        fireEvent.click(defender);
        expect(post).not.toHaveBeenCalled();
    });

    it("with changes closed the squad cannot be saved", async () => {
        calendar = { ...calendar, changes_open: false, message: CLOSED };
        render(<MyTeamView teamId="t1" />);
        expect(await screen.findByText(CLOSED)).toBeDefined();
        const save = screen.getByRole("button", { name: "Guardar plantel" }) as HTMLButtonElement;
        expect(save.disabled).toBe(true);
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
    it("outside the building period says when it opens", async () => {
        calendar = { ...calendar, can_create_team: false,
            create_message: "Los equipos nuevos se arman en el período de armado. El próximo abre el miércoles 15/11 a las 00:00." };
        render(<NewTeamPage />);
        expect(await screen.findByText(/El próximo abre el miércoles 15\/11/)).toBeDefined();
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
