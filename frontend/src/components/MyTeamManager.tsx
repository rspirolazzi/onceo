'use client';
import React, { useEffect, useState } from "react";
import PlayerSymbol from "./PlayerSymbol";
import { apiFrontend } from "@/lib/frontend";
import Link from "next/link";
import { Alert, Table, Form, Row, Col } from "react-bootstrap";
import { serverMessage, statusOf } from "@/lib/errors";
import { Matchday, useCalendar } from "@/lib/calendar";
import CalendarNotice from "./CalendarNotice";
import MatchdayPoints from "./MatchdayPoints";
import { puesto } from "@/lib/etiquetas";
import "./MyTeamManager.css"; // Estilos de la cancha
import { Player } from "@/models/players";

type Team = {
    id: string;
    name: string;
};

type MyTeamManagerProps = {
    teamId: string;
};

const puntos = (valor: number) => valor.toLocaleString("es-AR", { maximumFractionDigits: 1 });

export default function MyTeamManager({ teamId }: MyTeamManagerProps) {
    const [team, setTeam] = useState<Team | null>(null);
    const [players, setPlayers] = useState<Player[]>([]);
    const [selectedPlayers, setSelectedPlayers] = useState<Set<number>>(new Set());
    const [loading, setLoading] = useState(true);
    const [message, setMessage] = useState<string | null>(null);
    const [highlightedPlayer, setHighlightedPlayer] = useState<number | null>(null); // Estado para el jugador resaltado
    const [matchdays, setMatchdays] = useState<{ total: number; matchdays: Matchday[] }>({ total: 0, matchdays: [] });
    const calendar = useCalendar(teamId);
    // Only the starters change here; the squad is chosen in MyTeamView
    const closed = calendar?.starters.open === false;

    const loadPlayers = async () => {
        const playersResponse = await apiFrontend.get<Player[]>(`/my-team/my-players/my-team/${teamId}`);
        setPlayers(Array.isArray(playersResponse.data) ? playersResponse.data : []);
    };

    useEffect(() => {
        async function fetchData() {
            try {
                const teamResponse = await apiFrontend.get<Team>(`/my-team/teams/${teamId}`);
                setTeam(teamResponse.data);
                await loadPlayers();
                const points = await apiFrontend.get<{ total: number; matchdays: Matchday[] }>(`/my-team/my-players/my-team/${teamId}/matchdays`);
                if (Array.isArray(points.data?.matchdays)) setMatchdays(points.data);
            } catch (error) {
                console.error("Error fetching data");
            } finally {
                setLoading(false);
            }
        }
        fetchData();
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [teamId]);

    useEffect(() => {
        if (players.length) {
            setSelectedPlayers(players
                .filter(player => player.starter)
                .reduce((acc, player) => {
                    acc.add(player.id);
                    return acc;
                }, new Set<number>()));
        }
    }, [players]);

    const handleSwitchChange = async (playerId: number, position: string) => {
        const positionLimits: any = {
            Goalkeeper: 1,
            Defender: 4,
            Midfielder: 4,
            Attacker: 4,
        };

        const totalLimit = 11;

        const positionCount = Array.from(selectedPlayers).filter(
            (id) => players.find((player) => player.id === id)?.statistics[0].games.position === position
        ).length;

        if (closed) return;
        const isCurrentlySelected = selectedPlayers.has(playerId);
        const before = selectedPlayers;
        setMessage(null);

        if (isCurrentlySelected) {
            setSelectedPlayers((prev) => {
                const updated = new Set(prev);
                updated.delete(playerId);
                return updated;
            });
        } else if (
            selectedPlayers.size < totalLimit &&
            positionCount < positionLimits[position]
        ) {
            setSelectedPlayers((prev) => new Set(prev).add(playerId));
        } else {
            return; // No hay lugar para otro titular en ese puesto
        }

        try {
            if (!isCurrentlySelected) {
                await apiFrontend.post(`/my-team/my-players/my-team/${teamId}/starter/${playerId}`, {});
            } else {
                await apiFrontend.delete(`/my-team/my-players/my-team/${teamId}/starter/${playerId}`);
            }
        } catch (error) {
            // The server has the last word: its message is shown and the switch goes back
            setSelectedPlayers(before);
            setMessage(serverMessage(error, "No pudimos cambiar el titular. Probá de nuevo."));
            if (statusOf(error) === 409) {
                try {
                    await loadPlayers();
                } catch {
                    console.error("Error fetching players");
                }
            }
        }
    };

    const handleMouseEnter = (playerId: number) => setHighlightedPlayer(playerId);
    const handleMouseLeave = () => setHighlightedPlayer(null);

    const getPlayersByPosition = (position: string) =>
        Array.from(selectedPlayers)
            .map((id) => players.find((player) => player.id === id))
            .filter((player) => player?.statistics[0].games.position === position);

    if (loading) return <p className="pt-4">Cargando equipo…</p>;

    return (
        <>
            <h1>{team?.name ?? "Titulares"}</h1>
            <CalendarNotice calendar={calendar} />
            {!players.length ? (
                <div className="aviso">
                    <p>Este equipo todavía no tiene jugadores.</p>
                    <Link href={`/my-team/${teamId}/view`} className="btn btn-primary">Armar plantel</Link>
                </div>
            ) : (
                <Row className="g-4">
                    <Col lg={7}>
                        {message && <Alert variant="danger" onClose={() => setMessage(null)} dismissible>{message}</Alert>}
                        <p className="fs-5">
                            <strong>{selectedPlayers.size} de 11</strong> titulares elegidos
                        </p>
                        <div className="tabla-marco">
                            <Table>
                                <thead>
                                    <tr>
                                        <th>Jugador</th>
                                        <th className="text-center">Titular</th>
                                        <th className="text-end d-none d-sm-table-cell">Partidos</th>
                                        <th className="text-end" title="Lo que hizo en la temporada, para elegirlo. El equipo suma por fecha.">Temporada</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {players.map((player) => (
                                        <tr
                                            key={player.id}
                                            onMouseEnter={() => handleMouseEnter(player.id)}
                                            onMouseLeave={handleMouseLeave}
                                            className={highlightedPlayer === player.id ? "fila-elegida" : ""}
                                        >
                                            <td>
                                                <div className="d-flex align-items-center gap-3">
                                                    <PlayerSymbol position={player.statistics[0].games.position} />
                                                    <div>
                                                        <strong>{player.name}</strong>
                                                        <div className="text-secondary">
                                                            {puesto(player.statistics[0].games.position)}, {player.statistics[0].team.name}
                                                        </div>
                                                    </div>
                                                </div>
                                            </td>
                                            <td>
                                                <Form.Check
                                                    type="switch"
                                                    className="d-flex justify-content-center fs-5"
                                                    id={`switch-${player.id}`}
                                                    aria-label={`${player.name} es titular`}
                                                    checked={selectedPlayers.has(player.id)}
                                                    disabled={closed}
                                                    onChange={() =>
                                                        handleSwitchChange(player.id, player.statistics[0].games.position)
                                                    }
                                                />
                                            </td>
                                            <td className="text-end d-none d-sm-table-cell">{player.games_played || 0}</td>
                                            <td className={`text-end ${selectedPlayers.has(player.id) ? "fw-bold" : "text-secondary"}`}>{puntos(Number(player.current_score || 0))}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </Table>
                        </div>
                    </Col>
                    <Col lg={5}>
                        <div className="cancha">
                            <div className="cancha-lineas" aria-hidden="true" />
                            {["Attacker", "Midfielder", "Defender", "Goalkeeper"].map((position) => (
                                <div className="cancha-fila" key={position}>
                                    {getPlayersByPosition(position).map((player) => (
                                        <div
                                            key={player?.id}
                                            className={`cancha-jugador ${highlightedPlayer === player?.id ? "destacado" : ""}`}
                                            onMouseEnter={() => handleMouseEnter(player!.id)}
                                            onMouseLeave={handleMouseLeave}
                                        >
                                            <PlayerSymbol position={player?.statistics[0].games.position} size="sm" />
                                            <span>{player?.name}</span>
                                        </div>
                                    ))}
                                </div>
                            ))}
                        </div>
                    </Col>
                </Row>
            )}
            <MatchdayPoints total={matchdays.total} matchdays={matchdays.matchdays} />
        </>
    );
}
