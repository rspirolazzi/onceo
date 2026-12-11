'use client';
import React, { useEffect, useState } from "react";
import PlayerSymbol from "./PlayerSymbol";
import { apiFrontend } from "@/lib/frontend";
import { Player } from "@/models/players";
import PlayerSelect from "./PlayerSelect";

type MyTeamPlayerSelectProps = {
    teamId: string;
    onChange: (updatedPlayers: Player[]) => void
};

const PUESTOS = [
    { position: "Goalkeeper", titulo: "Arqueros", agregar: "Agregar arqueros", lugares: 3 },
    { position: "Defender", titulo: "Defensores", agregar: "Agregar defensores", lugares: 4 },
    { position: "Midfielder", titulo: "Mediocampistas", agregar: "Agregar mediocampistas", lugares: 4 },
    { position: "Attacker", titulo: "Delanteros", agregar: "Agregar delanteros", lugares: 4 },
] as const;

export default function MyTeamPlayerSelect({ teamId, onChange }: MyTeamPlayerSelectProps) {
    const [players, setPlayers] = useState<Player[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function fetchPlayers() {
            try {
                const response = await apiFrontend.get<Player[]>(`/my-team/my-players/my-team/${teamId}`);
                setPlayers(Array.isArray(response.data) ? response.data : []);
            } catch (error) {
                console.error("Error fetching players:", error);
            } finally {
                setLoading(false);
            }
        }
        fetchPlayers();
    }, [teamId]);

    useEffect(() => {
        onChange(players);
    }, [players]);

    if (loading) return <p>Cargando plantel…</p>;

    return (
        <div className="plantel">
            {PUESTOS.map(({ position, titulo, agregar, lugares }) => {
                const delPuesto = players.filter((player) => player.statistics[0].games.position === position);
                const libres = lugares - delPuesto.length;
                return (
                    <section key={position}>
                        <h2 className="h4">
                            {titulo} <small className="text-secondary fw-normal">{delPuesto.length} de {lugares}</small>
                        </h2>
                        {delPuesto.length > 0 && (
                            <ul>
                                {delPuesto.map((player) => (
                                    <li key={player.id}>
                                        <PlayerSymbol position={player.statistics[0].games.position} />
                                        <div className="flex-grow-1">
                                            <strong>{player.name}</strong>
                                            <div className="text-secondary">{player.statistics[0].team.name}</div>
                                        </div>
                                        <button
                                            type="button"
                                            className="btn btn-outline-danger btn-sm"
                                            aria-label={`Quitar a ${player.name}`}
                                            onClick={() => setPlayers((prev) => prev.filter(({ id }) => id !== player.id))}
                                        >
                                            Quitar
                                        </button>
                                    </li>
                                ))}
                            </ul>
                        )}
                        {libres > 0 && (
                            <PlayerSelect
                                title={agregar}
                                position={position}
                                selectionLimit={libres}
                                excludeIds={players.map(({ id }) => id)}
                                onAdd={(selected) => setPlayers((prev) => [...prev, ...selected])}
                            />
                        )}
                    </section>
                );
            })}
        </div>
    );
}
