import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const get = vi.fn();
const patch = vi.fn();
const update = vi.fn();
const signOut = vi.fn();
const fetchMock = vi.fn();
let session: any;

vi.mock("next/navigation", () => ({ usePathname: () => "/profile", useRouter: () => ({ replace: vi.fn() }) }));
vi.mock("next-auth/react", () => ({
    useSession: () => ({ data: session, status: "authenticated", update }),
    signOut: (...args: unknown[]) => signOut(...args),
}));
vi.mock("@/lib/frontend", () => ({ apiFrontend: { get: (...a: unknown[]) => get(...a), patch: (...a: unknown[]) => patch(...a) } }));

const { default: Profile, photoProblem } = await import("@/components/Profile");
const { default: Header } = await import("@/components/Header");

const ana = {
    _id: "64b0", provider: "google", id: "g-1", email: "ana@example.com", name: "Ana", age: 15,
    acceptance: { version: "1", accepted_at: "2026-12-11T10:00:00Z" }, accepted: true, has_photo: false,
};

beforeEach(() => {
    session = { user: { name: "Ana", email: "ana@example.com", registered: true, accepted: true, hasPhoto: false, jwt: "t" } };
    get.mockResolvedValue({ data: ana });
    vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
    cleanup();
    vi.clearAllMocks();
    vi.unstubAllGlobals();
});

describe("Profile", () => {
    it("shows name, age, email and the accepted version with its date", async () => {
        render(<Profile />);
        expect(await screen.findByText("ana@example.com")).toBeDefined();
        expect(screen.getByText("15 años")).toBeDefined();
        expect(screen.getByText(/Aceptaste la versión 1 el 11 de diciembre de 2026/)).toBeDefined();
    });

    it("changes name and age", async () => {
        patch.mockResolvedValue({ data: { ...ana, name: "Ana María", age: 16 } });
        render(<Profile />);
        fireEvent.change(await screen.findByLabelText("Nombre"), { target: { value: " Ana María " } });
        fireEvent.change(screen.getByLabelText("Edad"), { target: { value: "16" } });
        fireEvent.click(screen.getByRole("button", { name: "Guardar cambios" }));
        await screen.findByText("Guardamos tus datos.");
        expect(patch).toHaveBeenCalledWith("/users/me", { name: "Ana María", age: 16 });
        fireEvent.change(screen.getByLabelText("Edad"), { target: { value: "130" } });
        fireEvent.click(screen.getByRole("button", { name: "Guardar cambios" }));
        expect(screen.getByText("Indicá tu edad, entre 0 y 120 años.")).toBeDefined();
        expect(patch).toHaveBeenCalledTimes(1);
    });

    it("without a photo shows the generic symbol, never an image", async () => {
        const { container } = render(<Profile />);
        await screen.findByText("ana@example.com");
        expect(container.querySelector("img")).toBeNull();
        expect(container.querySelector(".player-symbol svg")).not.toBeNull();
    });

    it("shows the uploaded photo from its own route", async () => {
        get.mockResolvedValue({ data: { ...ana, has_photo: true } });
        const { container } = render(<Profile />);
        await screen.findByText("ana@example.com");
        expect(container.querySelector("img")?.getAttribute("src")).toMatch(/^\/api\/account\/photo/);
        expect(screen.getByRole("button", { name: "Quitar foto" })).toBeDefined();
    });

    it("uploads a valid photo and checks type and size first", async () => {
        fetchMock.mockResolvedValue({ status: 204 });
        render(<Profile />);
        const input = (await screen.findByLabelText("Subir foto")) as HTMLInputElement;
        fireEvent.change(input, { target: { files: [new File(["gif"], "a.gif", { type: "image/gif" })] } });
        expect(screen.getByText("La foto tiene que ser JPG, PNG o WebP.")).toBeDefined();
        expect(fetchMock).not.toHaveBeenCalled();
        const file = new File(["jpg"], "a.jpg", { type: "image/jpeg" });
        fireEvent.change(input, { target: { files: [file] } });
        await screen.findByText("Subimos tu foto.");
        expect(fetchMock).toHaveBeenCalledWith("/api/account/photo", { method: "PUT", body: file, headers: { "Content-Type": "image/jpeg" } });
        expect(update).toHaveBeenCalled();
    });

    it("explains a photo rejected by the server", async () => {
        fetchMock.mockResolvedValue({ status: 422 });
        render(<Profile />);
        fireEvent.change(await screen.findByLabelText("Subir foto"), { target: { files: [new File(["x"], "a.png", { type: "image/png" })] } });
        expect(await screen.findByText("No pudimos abrir la foto. Probá con otra.")).toBeDefined();
    });

    it("asks before deleting, says what is deleted, and signs out at the end", async () => {
        fetchMock.mockResolvedValue({ status: 204 });
        render(<Profile />);
        fireEvent.click(await screen.findByRole("button", { name: "Borrar mi cuenta" }));
        expect(fetchMock).not.toHaveBeenCalled();
        const dialog = await screen.findByRole("dialog");
        expect(within(dialog).getByText(/todos tus equipos/)).toBeDefined();
        expect(within(dialog).getByText(/No se puede deshacer/)).toBeDefined();
        fireEvent.click(within(dialog).getByRole("button", { name: "Sí, borrar todo" }));
        await waitFor(() => expect(signOut).toHaveBeenCalledWith({ callbackUrl: "/" }));
        expect(fetchMock).toHaveBeenCalledWith("/api/account", { method: "DELETE" });
    });

    it("keeps the session and says so when the deletion fails", async () => {
        fetchMock.mockResolvedValue({ status: 502 });
        render(<Profile />);
        fireEvent.click(await screen.findByRole("button", { name: "Borrar mi cuenta" }));
        fireEvent.click(within(await screen.findByRole("dialog")).getByRole("button", { name: "Sí, borrar todo" }));
        expect(await screen.findByText(/Tu cuenta sigue/)).toBeDefined();
        expect(signOut).not.toHaveBeenCalled();
    });
});

describe("photoProblem", () => {
    it("accepts JPG, PNG and WebP up to 2 MB", () => {
        expect(photoProblem(new File(["x"], "a.webp", { type: "image/webp" }))).toBeNull();
        expect(photoProblem(new File([new Uint8Array(2 * 1024 * 1024 + 1)], "a.png", { type: "image/png" }))).toMatch(/2 MB/);
    });
});

describe("Header", () => {
    it("shows the generic symbol without an uploaded photo, and the own photo with one", () => {
        const { container, unmount } = render(<Header />);
        expect(container.querySelector("#user-menu img")).toBeNull();
        expect(container.querySelector("#user-menu .player-symbol")).not.toBeNull();
        unmount();
        session.user.hasPhoto = true;
        const again = render(<Header />);
        expect(again.container.querySelector("#user-menu img")?.getAttribute("src")).toMatch(/^\/api\/account\/photo/);
    });
});
