import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { LEGAL_VERSION } from "@/legal/version";

const replace = vi.fn();
const signOut = vi.fn();
const update = vi.fn();
const post = vi.fn();
const get = vi.fn();
let session: any;

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace }), usePathname: () => "/auth/registro" }));
vi.mock("next-auth/react", () => ({
    useSession: () => ({ data: session, status: session ? "authenticated" : "unauthenticated", update }),
    signOut: (...args: unknown[]) => signOut(...args),
}));
vi.mock("@/lib/frontend", () => ({ apiFrontend: { get: (...a: unknown[]) => get(...a), post: (...a: unknown[]) => post(...a) } }));

const { default: RegisterForm, validate } = await import("@/components/RegisterForm");

const newcomer = { name: "Ana Pérez", email: "ana@example.com", registered: false, accepted: false, jwt: "t" };

beforeEach(() => {
    session = { user: { ...newcomer } };
    post.mockResolvedValue({ data: {} });
});

afterEach(() => {
    cleanup();
    vi.clearAllMocks();
});

const age = () => screen.getByLabelText("Edad");
const checkbox = () => screen.getByRole("checkbox");
const send = () => fireEvent.click(screen.getByRole("button", { name: "Crear mi cuenta" }));

describe("RegisterForm", () => {
    it("shows Google's name and email, and an unchecked acceptance with links to both texts", () => {
        render(<RegisterForm />);
        expect((screen.getByLabelText("Nombre") as HTMLInputElement).value).toBe("Ana Pérez");
        expect((screen.getByLabelText("Email") as HTMLInputElement).value).toBe("ana@example.com");
        expect((checkbox() as HTMLInputElement).checked).toBe(false);
        expect(screen.getByRole("link", { name: "términos y condiciones" }).getAttribute("href")).toBe("/legal/terminos");
        expect(screen.getByRole("link", { name: "política de privacidad" }).getAttribute("href")).toBe("/legal/privacidad");
    });

    it("does not send without a valid age or without the acceptance, and says what is missing", () => {
        render(<RegisterForm />);
        send();
        expect(screen.getByText("Indicá tu edad, entre 0 y 120 años.")).toBeDefined();
        expect(screen.getByText(/tenés que aceptar los términos/)).toBeDefined();
        fireEvent.change(age(), { target: { value: "15" } });
        send();
        expect(screen.queryByText("Indicá tu edad, entre 0 y 120 años.")).toBeNull();
        expect(post).not.toHaveBeenCalled();
    });

    it("creates the account with the current version and refreshes the session", async () => {
        render(<RegisterForm />);
        fireEvent.change(age(), { target: { value: "12" } });
        fireEvent.click(checkbox());
        send();
        await waitFor(() => expect(replace).toHaveBeenCalledWith("/my-team"));
        expect(post).toHaveBeenCalledWith("/users/me", { name: "Ana Pérez", age: 12, accepted_version: LEGAL_VERSION });
        expect(update).toHaveBeenCalled();
    });

    it("cancelling signs out without saving anything", () => {
        render(<RegisterForm />);
        fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
        expect(signOut).toHaveBeenCalledWith({ callbackUrl: "/" });
        expect(post).not.toHaveBeenCalled();
    });

    it("asks an existing account to accept a new version, with its data loaded", async () => {
        session = { user: { ...newcomer, registered: true } };
        get.mockResolvedValue({ data: { name: "Ana", age: 16, acceptance: { version: "0", accepted_at: "2026-01-01" } } });
        render(<RegisterForm />);
        expect(await screen.findByRole("heading", { name: "Actualizamos los términos" })).toBeDefined();
        await waitFor(() => expect((age() as HTMLInputElement).value).toBe("16"));
    });

    it("sends whoever already accepted to their teams", () => {
        session = { user: { ...newcomer, registered: true, accepted: true } };
        render(<RegisterForm />);
        expect(replace).toHaveBeenCalledWith("/my-team");
    });
});

describe("validate", () => {
    it("accepts any age from 0 to 120", () => {
        for (const value of ["0", "9", "17", "120"]) expect(validate("Ana", value, true)).toEqual({});
        for (const value of ["", "-1", "121", "1.5", "abc"]) expect(validate("Ana", value, true).age).toBeDefined();
    });

    it("requires a name of up to 60 characters", () => {
        expect(validate("  ", "20", true).name).toBeDefined();
        expect(validate("x".repeat(61), "20", true).name).toBeDefined();
    });
});
