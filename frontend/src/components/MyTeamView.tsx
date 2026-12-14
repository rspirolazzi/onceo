'use client';
import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Alert, Button } from "react-bootstrap";
import { apiFrontend } from "@/lib/frontend";
import { MyTeam } from "../../models/MyTeams";
import MyTeamPlayerSelect from "./MyTeamPlayerSelect";
import { Player } from "@/models/players";
import { serverMessage } from "@/lib/errors";
import { useCalendar } from "@/lib/calendar";
import CalendarNotice from "./CalendarNotice";

type MyTeamViewProps = {
    teamId: string;
};

export default function MyTeamView({ teamId }: MyTeamViewProps) {
    const [team, setTeam] = useState<MyTeam>();
    const [players, setPlayers] = useState<Player[]>([]);
    const [loading, setLoading] = useState(true);
    const [resultado, setResultado] = useState<"guardado" | "error" | null>(null);
    const [error, setError] = useState("");
    const calendar = useCalendar(teamId);
    // The squad stays fixed while the league is played (spec 006)
    const closed = calendar?.squad.open === false;

    useEffect(() => {
        async function fetchTeam() {
            try {
                const response = await apiFrontend.get<MyTeam>(`/my-team/teams/${teamId}`);
                setTeam(response.data);
            } catch (error) {
                console.error("Error fetching team details");
            } finally {
                setLoading(false);
            }
        }
        fetchTeam();
    }, [teamId]);

    const handleSave = async () => {
        try {
            // Only the ids: the server knows each player's position and points
            await apiFrontend.put(`/my-team/my-players/my-team/${teamId}`, players.map((player) => player.id));
            setResultado("guardado");
        } catch (error) {
            // The squad on screen stays as it is, so it can be fixed and saved again
            setError(serverMessage(error, "No pudimos guardar el plantel. Probá de nuevo."));
            setResultado("error");
        }
    };

    if (loading) return <p className="pt-4">Cargando equipo…</p>;

    if (!team?.name) {
        return (
            <>
                <h1>Equipo no disponible</h1>
                <p>No pudimos abrir este equipo. <Link href="/my-team">Volver a mis equipos</Link></p>
            </>
        );
    }

    return (
        <>
            <h1>{team.name}</h1>
            <CalendarNotice calendar={calendar} />
            <MyTeamPlayerSelect
                teamId={teamId}
                onChange={(updatedPlayers: Player[]) => {
                    setPlayers(updatedPlayers);
                    setResultado(null);
                }}
            />
            <div className="d-flex flex-wrap align-items-center gap-3 mt-4">
                <Button size="lg" onClick={handleSave} disabled={closed}>Guardar plantel</Button>
                <Link href={`/my-team/${teamId}/manage`}>Elegir titulares</Link>
            </div>
            {resultado === "guardado" && <Alert variant="success" className="mt-3">Plantel guardado.</Alert>}
            {resultado === "error" && <Alert variant="danger" className="mt-3">{error}</Alert>}
        </>
    );
}
