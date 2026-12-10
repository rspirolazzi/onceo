import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import LoginPage from "@/app/auth/login/page";

const fetchMock = vi.fn();
const button = () => screen.queryByRole("button", { name: "Ingresar con Google" });

beforeEach(() => {
    vi.stubGlobal("fetch", fetchMock);
    vi.spyOn(console, "error").mockImplementation(() => {});
});

afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
    fetchMock.mockReset();
});

describe("LoginPage", () => {
    it("offers Google when it is configured", async () => {
        fetchMock.mockResolvedValue(Response.json({ google: { id: "google" } }));
        render(<LoginPage />);
        await waitFor(() => expect(fetchMock).toHaveBeenCalledWith("/api/auth/providers"));
        expect(button()).not.toBeNull();
    });

    it("explains that Google is not configured when the list is empty", async () => {
        fetchMock.mockResolvedValue(Response.json({}));
        render(<LoginPage />);
        expect(await screen.findByText("El ingreso con Google no está configurado.")).toBeDefined();
        expect(button()).toBeNull();
    });

    it("keeps the button when the providers cannot be read", async () => {
        fetchMock.mockResolvedValue(new Response(null, { status: 500 }));
        render(<LoginPage />);
        await waitFor(() => expect(console.error).toHaveBeenCalled());
        expect(button()).not.toBeNull();
    });
});
