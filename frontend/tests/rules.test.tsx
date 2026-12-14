import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import RulesPage from "@/app/rules/page";

afterEach(cleanup);

describe("RulesPage", () => {
    it("says that each user is responsible for their starters", () => {
        render(<RulesPage />);
        expect(screen.getByRole("heading", { name: /Vos elegís a tus titulares/ })).toBeDefined();
        expect(screen.getByText(/no informa lesiones, suspensiones ni convocatorias/)).toBeDefined();
    });

    it("explains the squad lock, the starters lock and points by matchday", () => {
        const { container } = render(<RulesPage />);
        expect(container.textContent).toMatch(/El plantel queda fijo mientras se juega la liga/);
        expect(container.textContent).toMatch(/recesos/);
        expect(container.textContent).toMatch(/Los titulares se cambian hasta unas horas antes de cada fecha/);
        expect(container.textContent).toMatch(/Cada fecha suma solo a quienes eran titulares cuando se cerraron los titulares/);
        expect(container.textContent).not.toMatch(/período de armado/);
    });

    it("does not announce prizes", () => {
        const { container } = render(<RulesPage />);
        expect(container.textContent).not.toMatch(/premio/i);
    });
});
