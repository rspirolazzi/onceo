import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import TermsPage from "@/app/legal/terminos/page";
import PrivacyPage from "@/app/legal/privacidad/page";
import Footer from "@/components/Footer";
import { LEGAL_VERSION } from "@/legal/version";

const OWNER = { LEGAL_OWNER: "Responsable de Prueba", LEGAL_CONTACT_EMAIL: "contacto@example.com", LEGAL_ADDRESS: "Calle 1, La Plata" };

function withOwner(values: Record<string, string>) {
    for (const [name, value] of Object.entries(values)) vi.stubEnv(name, value);
}

const headings = () => screen.getAllByRole("heading", { level: 2 }).map((h) => h.textContent ?? "");

afterEach(() => {
    cleanup();
    vi.unstubAllEnvs();
});

// One heading per topic required by FR-011 and FR-012, in the order of the spec
const TERMS_TOPICS = [/responsable/i, /gratuito/i, /independiente/i, /menores/i, /conducta.*foto/i,
    /titulares/i, /datos del fútbol/i, /cierre/i, /cambios/i, /ley aplicable/i];
const PRIVACY_TOPICS = [/responsable/i, /qué datos/i, /para qué/i, /dónde/i, /no se venden.*publicidad/i,
    /servicios externos/i, /cuánto tiempo/i, /verlos, corregirlos y borrarlos/i, /autoridad de control/i,
    /menores/i, /cookies/i];

describe.each([
    ["TermsPage", TermsPage, "Términos y condiciones", TERMS_TOPICS],
    ["PrivacyPage", PrivacyPage, "Privacidad y uso de datos", PRIVACY_TOPICS],
])("%s", (_, Page, title, topics) => {
    it("shows its title, version and date", () => {
        withOwner(OWNER);
        render(<Page />);
        expect(screen.getByRole("heading", { level: 1, name: title })).toBeDefined();
        expect(screen.getByText(new RegExp(`Versión ${LEGAL_VERSION}, vigente desde el \\d+ de \\w+ de \\d{4}`))).toBeDefined();
    });

    it("covers every required topic", () => {
        withOwner(OWNER);
        render(<Page />);
        for (const topic of topics) expect(headings().some((h) => topic.test(h)), String(topic)).toBe(true);
    });

    it("shows who is responsible and how to contact them", () => {
        withOwner(OWNER);
        render(<Page />);
        const section = screen.getAllByRole("region")[0];
        expect(within(section).getByText(/Responsable de Prueba/)).toBeDefined();
        expect(within(section).getByRole("link", { name: "contacto@example.com" })).toBeDefined();
        expect(screen.queryByRole("alert")).toBeNull();
    });

    it("warns that the text is incomplete without the owner's details", () => {
        withOwner({ LEGAL_OWNER: "Responsable de Prueba", LEGAL_CONTACT_EMAIL: "change-me" });
        render(<Page />);
        expect(screen.getByRole("alert").textContent).toMatch(/Texto incompleto/);
    });
});

describe("Footer", () => {
    it("links to both legal texts", () => {
        render(<Footer />);
        expect(screen.getByRole("link", { name: "Términos y condiciones" }).getAttribute("href")).toBe("/legal/terminos");
        expect(screen.getByRole("link", { name: "Privacidad y uso de datos" }).getAttribute("href")).toBe("/legal/privacidad");
    });

    it("says that Onceo is an independent game", () => {
        render(<Footer />);
        expect(screen.getByText(/juego independiente, sin relación con clubes, ligas, asociaciones ni jugadores/)).toBeDefined();
    });
});
