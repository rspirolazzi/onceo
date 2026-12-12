'use client';
import React from "react";
import { Alert } from "react-bootstrap";
import { CalendarStatus } from "@/lib/calendar";

/** Whether the team can change now and until when (spec 005, US4). */
export default function CalendarNotice({ calendar }: { calendar: CalendarStatus | null }) {
    if (!calendar) return null;
    return (
        <Alert variant={calendar.changes_open ? "info" : "warning"} className="mb-4" role="status">
            {!calendar.changes_open && <strong>Cambios cerrados. </strong>}
            {calendar.message}
        </Alert>
    );
}
