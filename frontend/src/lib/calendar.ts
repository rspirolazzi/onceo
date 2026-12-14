import { useEffect, useState } from "react";
import { apiFrontend } from "@/lib/frontend";

/** One of the two locks (spec 006): the squad or the starters. The message comes ready to show. */
export type Lock = {
    open: boolean;
    closes_at: string | null;
    opens_at: string | null;
    message: string;
};

/** GET /my-team/calendar (spec 006, contracts/api.md). Times in UTC. */
export type CalendarStatus = {
    now: string;
    timezone: string;
    league: { id: number; season: number; start: string; end: string; squad_lock_days: number; starters_lock_hours: number } | null;
    current: { name: string; start: string; end: string } | null;
    next: { name: string; start: string; starters_close_at: string } | null;
    squad: Lock;
    starters: Lock;
    can_create_team: boolean;
    create_message: string | null;
};

export type Matchday = {
    name: string;
    start: string;
    points: number;
    players: { id: number; name: string | null; position: string | null; starter: boolean; points: number }[];
};

/**
 * The calendar, or null while it loads or if it could not be read: the server checks the rules anyway.
 * With a team, the squad lock is that team's: one created late can still choose its players.
 */
export function useCalendar(teamId?: string): CalendarStatus | null {
    const [status, setStatus] = useState<CalendarStatus | null>(null);
    useEffect(() => {
        const url = teamId ? `/my-team/calendar?team=${encodeURIComponent(teamId)}` : "/my-team/calendar";
        apiFrontend
            .get<CalendarStatus>(url)
            .then(({ data }) => setStatus(data && typeof data.squad?.open === "boolean" && typeof data.starters?.open === "boolean" ? data : null))
            .catch(() => setStatus(null));
    }, [teamId]);
    return status;
}
