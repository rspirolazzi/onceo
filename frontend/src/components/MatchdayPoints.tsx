'use client';
import React from "react";
import { Accordion, Table } from "react-bootstrap";
import { Matchday } from "@/lib/calendar";
import { puesto } from "@/lib/etiquetas";

const puntos = (valor: number) => valor.toLocaleString("es-AR", { maximumFractionDigits: 1 });

/** Points of each matchday with the starters it had when it started; the total is their sum (spec 005, US1). */
export default function MatchdayPoints({ total, matchdays }: { total: number; matchdays: Matchday[] }) {
    return (
        <section className="mt-5">
            <h2 className="h4">Puntos por fecha</h2>
            <p className="fs-5">
                Total del equipo: <strong>{puntos(total)}</strong>
            </p>
            {!matchdays.length ? (
                <p className="text-secondary">Todavía no empezó ninguna fecha para este equipo.</p>
            ) : (
                <Accordion alwaysOpen>
                    {matchdays.map((matchday, index) => (
                        <Accordion.Item eventKey={String(index)} key={matchday.name}>
                            <Accordion.Header>
                                <span className="flex-grow-1">{matchday.name}</span>
                                <strong className="me-3">{puntos(matchday.points)}</strong>
                            </Accordion.Header>
                            <Accordion.Body>
                                {!matchday.players.length ? (
                                    <p className="mb-0 text-secondary">El equipo todavía no tenía jugadores cuando empezó esta fecha.</p>
                                ) : (
                                    <Table size="sm" className="mb-0">
                                        <thead>
                                            <tr>
                                                <th>Jugador</th>
                                                <th>Rol</th>
                                                <th className="text-end">Puntos</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            {matchday.players.map((player) => (
                                                <tr key={player.id}>
                                                    <td>
                                                        {player.name ?? `Jugador ${player.id}`}
                                                        {player.position && <span className="text-secondary"> · {puesto(player.position)}</span>}
                                                    </td>
                                                    <td>{player.starter ? "Titular" : "Suplente: no suma"}</td>
                                                    <td className={`text-end ${player.starter ? "fw-bold" : "text-secondary"}`}>{puntos(player.points)}</td>
                                                </tr>
                                            ))}
                                        </tbody>
                                    </Table>
                                )}
                            </Accordion.Body>
                        </Accordion.Item>
                    ))}
                </Accordion>
            )}
        </section>
    );
}
