import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const put = vi.fn();
const post = vi.fn();
const del = vi.fn();

vi.mock("next/navigation", () => ({ usePathname: () => "/my-team", useRouter: () => ({ push: vi.fn(), replace: vi.fn() }) }));
vi.mock("@/lib/frontend", () => ({
    apiFrontend: {
        get: (...a: unknown[]) => get(...a),
        put: (...a: unknown[]) => put(...a),
        post: (...a: unknown[]) => post(...a),
        delete: (...a: unknown[]) => del(...a),
    },
}));

const { default: MyTeamView } = await import("@/components/MyTeamView");
const { default: MyTeamManager } = await import("@/components/MyTeamManager");

const player = (id: number, name: string, position: string, starter = false, current_score = 0) => ({
    _id: `mongo-${id}`, id, name, starter, current_score, games_played: 1,
    statistics: [{ games: { position }, team: { name: "Club" } }],
});

const failure = (status: number, detail: string) => ({ response: { status, data: { detail } } });

let squad: ReturnType<typeof player>[];

beforeEach(() => {
    squad = [player(10, "Arquero Uno", "Goalkeeper", true, 7), player(20, "Defensor Dos", "Defender", false, 3)];
    get.mockImplementation(async (url: string) => {
        if (url.startsWith("/my-team/teams/")) return { data: { _id: "t1", name: "Equipo de Ana" } };
        if (url.startsWith("/my-team/my-players/")) return { data: squad };
        return { data: [] };
    });
});

afterEach(() => {
    cleanup();
    vi.clearAllMocks();
});

describe("Saving the squad", () => {
    it("sends only the player ids", async () => {
        put.mockResolvedValue({ data: squad });
        render(<MyTeamView teamId="t1" />);
        await screen.findByText("Arquero Uno");
        fireEvent.click(screen.getByRole("button", { name: "Guardar plantel" }));
        await screen.findByText("Plantel guardado.");
        expect(put).toHaveBeenCalledWith("/my-team/my-players/my-team/t1", [10, 20]);
    });

    it("shows the server's message and keeps the squad on screen", async () => {
        put.mockRejectedValue(failure(422, "El plantel puede tener hasta 3 arqueros"));
        render(<MyTeamView teamId="t1" />);
        await screen.findByText("Arquero Uno");
        fireEvent.click(screen.getByRole("button", { name: "Guardar plantel" }));
        expect(await screen.findByText("El plantel puede tener hasta 3 arqueros")).toBeDefined();
        expect(screen.getByText("Defensor Dos")).toBeDefined();
    });

    it("without an answer from the server shows a general message", async () => {
        put.mockRejectedValue(new Error("Network Error"));
        render(<MyTeamView teamId="t1" />);
        await screen.findByText("Arquero Uno");
        fireEvent.click(screen.getByRole("button", { name: "Guardar plantel" }));
        expect(await screen.findByText("No pudimos guardar el plantel. Probá de nuevo.")).toBeDefined();
    });
});

describe("Choosing starters", () => {
    it("uses the player's id and adds only the starters' points", async () => {
        post.mockResolvedValue({ data: [] });
        render(<MyTeamManager teamId="t1" />);
        const defender = await screen.findByLabelText("Defensor Dos es titular");
        expect(await screen.findByText("1 de 11")).toBeDefined();
        fireEvent.click(defender);
        await waitFor(() => expect(post).toHaveBeenCalledWith("/my-team/my-players/my-team/t1/starter/20", {}));
        expect(screen.getByText("2 de 11")).toBeDefined();
    });

    it("when the server says no, the switch goes back and its message is shown", async () => {
        post.mockRejectedValue(failure(422, "Ya tenés 4 defensores titulares"));
        render(<MyTeamManager teamId="t1" />);
        const defender = (await screen.findByLabelText("Defensor Dos es titular")) as HTMLInputElement;
        fireEvent.click(defender);
        expect(await screen.findByText("Ya tenés 4 defensores titulares")).toBeDefined();
        expect(defender.checked).toBe(false);
        expect(await screen.findByText("1 de 11")).toBeDefined();
    });

    it("if the squad changed in another tab, it is loaded again", async () => {
        del.mockRejectedValue(failure(409, "Tu plantel cambió en otra pestaña. Lo volvimos a cargar"));
        render(<MyTeamManager teamId="t1" />);
        const keeper = await screen.findByLabelText("Arquero Uno es titular");
        squad = [player(10, "Arquero Uno", "Goalkeeper", true, 7)];
        fireEvent.click(keeper);
        expect(await screen.findByText("Tu plantel cambió en otra pestaña. Lo volvimos a cargar", {}, { timeout: 4000 })).toBeDefined();
        await waitFor(() => expect(screen.queryByText("Defensor Dos")).toBeNull(), { timeout: 4000 });
        expect(del).toHaveBeenCalledWith("/my-team/my-players/my-team/t1/starter/10");
    });
});
