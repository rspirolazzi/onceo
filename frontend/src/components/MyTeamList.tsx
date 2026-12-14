'use client';
import { apiFrontend } from "@/lib/frontend";
import Link from "next/link";
import { useSession } from "next-auth/react";
import { useEffect, useState } from "react";
import { MyTeam } from "../../models/MyTeams";

// The team's total: the sum of its starters' points in each match (spec 006)
const puntos = (valor: number) => valor.toLocaleString("es-AR", { maximumFractionDigits: 1 });

export default function MyTeamList() {
    const { status } = useSession();
    const [teams, setTeams] = useState<MyTeam[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (status !== "authenticated") return;
        async function fetchTeams() {
            try {
                const response = await apiFrontend.get<MyTeam[]>("/my-team/teams");
                // El gateway responde 200 con un objeto { detail } cuando hay un error
                setTeams(Array.isArray(response.data) ? response.data : []);
            } catch (error) {
                console.error("Error fetching my team");
            } finally {
                setLoading(false);
            }
        }
        fetchTeams();
    }, [status]);

    if (status === "unauthenticated") {
        return (
            <>
                <h1>Mis equipos</h1>
                <div className="aviso">
                    <p>Ingresá con tu cuenta para armar tu equipo.</p>
                    <Link href="/auth/login" className="btn btn-primary">Ingresar</Link>
                </div>
            </>
        );
    }

    return (
        <>
            <div className="d-flex flex-wrap align-items-center justify-content-between gap-3">
                <h1>Mis equipos</h1>
                {teams.length > 0 && <Link href="/my-team/new" className="btn btn-primary">Crear equipo</Link>}
            </div>
            {loading ? (
                <p>Cargando tus equipos…</p>
            ) : teams.length ? (
                <ul className="mis-equipos">
                    {teams.map((team) => (
                        <li key={team._id}>
                            <div>
                                <h2 className="h4 mb-0">{team.name}</h2>
                                <p className="mb-0 text-secondary">
                                    Puntos: <strong className="text-body">{puntos(Number(team.points || 0))}</strong>
                                </p>
                            </div>
                            <div className="d-flex flex-wrap gap-2">
                                <Link href={`/my-team/${team._id}/view`} className="btn btn-outline-dark">Armar plantel</Link>
                                <Link href={`/my-team/${team._id}/manage`} className="btn btn-primary">Titulares y puntos</Link>
                            </div>
                        </li>
                    ))}
                </ul>
            ) : (
                <div className="aviso">
                    <p>Todavía no tenés equipos. Creá uno y elegí tus jugadores.</p>
                    <Link href="/my-team/new" className="btn btn-primary">Crear equipo</Link>
                </div>
            )}
        </>
    );
}
