import { readdirSync, readFileSync, statSync } from "fs";
import { join, resolve } from "path";
import { describe, expect, it } from "vitest";

// Sessions, profiles and form data never go to the logs (research R11)
function files(dir: string): string[] {
    return readdirSync(dir).flatMap((name) => {
        const path = join(dir, name);
        return statSync(path).isDirectory() ? files(path) : /\.(ts|tsx)$/.test(name) ? [path] : [];
    });
}

describe("logs", () => {
    const sources = files(resolve(process.cwd(), "src"));

    it("the web has no console.log, console.debug or console.info", () => {
        const found = sources.filter((path) => /console\.(log|debug|info)\(/.test(readFileSync(path, "utf8")));
        expect(found).toEqual([]);
    });

    it("the browser console only gets fixed messages, never errors that carry the session token", () => {
        const found = sources.filter((path) => /console\.\w+\([^)]*,/.test(readFileSync(path, "utf8")));
        expect(found).toEqual([]);
    });

    it("server code logs nothing about sessions or accounts", () => {
        const server = sources.filter((path) => /[\\/](app[\\/]api|lib)[\\/]/.test(path));
        expect(server.length).toBeGreaterThan(3);
        const found = server.filter((path) => /console\.\w+\(/.test(readFileSync(path, "utf8")));
        expect(found).toEqual([]);
    });
});
