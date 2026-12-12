'use client';
import React, { useState } from "react";
import Link from "next/link";
import { Alert } from "react-bootstrap";
import MyTeamForm from "@/components/MyTeamForm";
import { useRouter } from "next/navigation";
import { apiFrontend } from "@/lib/frontend";
import { useCalendar } from "@/lib/calendar";
import { serverMessage } from "@/lib/errors";
import { MyTeam } from "../../../../models/MyTeams";

export default function NewTeamPage() {
    const router = useRouter();
    const calendar = useCalendar();
    const [error, setError] = useState("");

    const handleCancel = () => {
        router.push("/my-team");
    };

    const handleSave = async (data: MyTeam) => {
        try {
            await apiFrontend.post("/my-team/teams", data);
            router.push("/my-team");
        } catch (error) {
            // The server decides whether a team can be created now (spec 005)
            setError(serverMessage(error, "No pudimos crear el equipo. Probá de nuevo."));
        }
    };

    if (calendar && !calendar.can_create_team) {
        return (
            <div style={{ maxWidth: "32rem" }}>
                <h1>Creá tu equipo</h1>
                <Alert variant="warning">{calendar.create_message}</Alert>
                <Link href="/my-team">Volver a mis equipos</Link>
            </div>
        );
    }

    return (
        <div style={{ maxWidth: "32rem" }}>
            <h1>Creá tu equipo</h1>
            {error && <Alert variant="danger">{error}</Alert>}
            <MyTeamForm onSave={handleSave} onCancel={handleCancel} />
        </div>
    );
}
