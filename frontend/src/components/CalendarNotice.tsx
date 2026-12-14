'use client';
import React from "react";
import { Alert } from "react-bootstrap";
import { CalendarStatus } from "@/lib/calendar";

/** Whether the squad and the starters can change now, and until when (spec 006, FR-020). */
export default function CalendarNotice({ calendar }: { calendar: CalendarStatus | null }) {
    if (!calendar) return null;
    const { squad, starters } = calendar;
    return (
        <Alert variant={squad.open && starters.open ? "info" : "warning"} className="mb-4" role="status">
            <p className="mb-1">
                <strong>{starters.open ? "Titulares: " : "Titulares cerrados. "}</strong>
                {starters.message}
            </p>
            <p className="mb-0">
                <strong>{squad.open ? "Plantel: " : "Plantel cerrado. "}</strong>
                {squad.message}
            </p>
        </Alert>
    );
}
