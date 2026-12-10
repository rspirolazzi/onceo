'use client';
import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Alert, Button } from "react-bootstrap";
import { apiFrontend } from "@/lib/frontend";
import { MyTeam } from "../../models/MyTeams";
import MyTeamPlayerSelect from "./MyTeamPlayerSelect";
import { Player } from "@/models/players";

type MyTeamViewProps = {
    teamId: string;
};

export default function MyTeamView({ teamId }: MyTeamViewProps) {
    const [team, setTeam] = useState<MyTeam>();
    const [players, setPlayers] = useState<Player[]>([]);
    const [loading, setLoading] = useState(true);
    const [resultado, setResultado] = useState<"guardado" | "error" | null>(null);

    useEffect(() => {
        async function fetchTeam() {
            try {
                const response = await apiFrontend.get<MyTeam>(`/my-team/teams/${teamId}`);
                setTeam(response.data);
            } catch (error) {
                console.error("Error fetching team details:", error);
            } finally {
                setLoading(false);
            }
        }
        fetchTeam();
    }, [teamId]);

    const handleSave = async () => {
        try {
            const { data } = await apiFrontend.put(`/my-team/my-players/my-team/${teamId}`, players);
            // El gateway responde 200 con { detail } cuando hay un error
            setResultado((data as any)?.detail ? "error" : "guardado");
        } catch (error) {
            console.error("Error saving team:", error);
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
            <MyTeamPlayerSelect
                teamId={teamId}
                onChange={(updatedPlayers: Player[]) => {
                    setPlayers(updatedPlayers);
                    setResultado(null);
                }}
            />
            <div className="d-flex flex-wrap align-items-center gap-3 mt-4">
                <Button size="lg" onClick={handleSave}>Guardar plantel</Button>
                <Link href={`/my-team/${teamId}/manage`}>Elegir titulares</Link>
            </div>
            {resultado === "guardado" && <Alert variant="success" className="mt-3">Plantel guardado.</Alert>}
            {resultado === "error" && <Alert variant="danger" className="mt-3">No pudimos guardar el plantel. Probá de nuevo.</Alert>}
        </>
    );
}
