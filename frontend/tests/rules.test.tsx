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

    it("explains the building period, when changes close and points by matchday", () => {
        const { container } = render(<RulesPage />);
        expect(container.textContent).toMatch(/período de armado/);
        expect(container.textContent).toMatch(/Mientras se juega, los cambios\s+están cerrados/);
        expect(container.textContent).toMatch(/Cada fecha suma solo a quienes eran titulares cuando\s+empezó/);
    });

    it("does not announce prizes", () => {
        const { container } = render(<RulesPage />);
        expect(container.textContent).not.toMatch(/premio/i);
    });
});
