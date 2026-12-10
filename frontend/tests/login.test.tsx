import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { getProviders } from "next-auth/react";
import LoginPage from "@/app/auth/login/page";

vi.mock("next-auth/react", () => ({ getProviders: vi.fn(), signIn: vi.fn() }));

const button = () => screen.queryByRole("button", { name: "Ingresar con Google" });

afterEach(cleanup);

describe("LoginPage", () => {
    it("offers Google when it is configured", async () => {
        vi.mocked(getProviders).mockResolvedValue({ google: { id: "google" } } as never);
        render(<LoginPage />);
        await waitFor(() => expect(getProviders).toHaveBeenCalled());
        expect(button()).not.toBeNull();
    });

    it("explains that Google is not configured", async () => {
        vi.mocked(getProviders).mockResolvedValue({} as never);
        render(<LoginPage />);
        expect(await screen.findByText("El ingreso con Google no está configurado.")).toBeDefined();
        expect(button()).toBeNull();
    });

    it("keeps the button when the providers cannot be read", async () => {
        vi.mocked(getProviders).mockResolvedValue(null);
        render(<LoginPage />);
        await waitFor(() => expect(getProviders).toHaveBeenCalled());
        expect(button()).not.toBeNull();
    });
});
