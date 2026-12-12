import { useEffect, useState } from "react";
import { apiFrontend } from "@/lib/frontend";

/** GET /my-team/calendar (spec 005, contracts/api.md). Times in UTC; the messages come ready to show. */
export type CalendarStatus = {
    now: string;
    timezone: string;
    changes_open: boolean;
    current: { name: string; start: string; end: string } | null;
    next: { name: string; start: string } | null;
    reopens_at: string | null;
    can_create_team: boolean;
    create_message: string | null;
    message: string;
};

export type Matchday = {
    name: string;
    start: string;
    points: number;
    players: { id: number; name: string | null; position: string | null; starter: boolean; points: number }[];
};

/** The calendar, or null while it loads or if it could not be read: the server checks the rules anyway. */
export function useCalendar(): CalendarStatus | null {
    const [status, setStatus] = useState<CalendarStatus | null>(null);
    useEffect(() => {
        apiFrontend
            .get<CalendarStatus>("/my-team/calendar")
            .then(({ data }) => setStatus(data && typeof data.changes_open === "boolean" ? data : null))
            .catch(() => setStatus(null));
    }, []);
    return status;
}
