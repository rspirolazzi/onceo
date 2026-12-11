'use client';
import { useEffect, useState } from "react";
import Link from "next/link";
import { Form } from "react-bootstrap";
import { Team } from "@/models/teams";
import { apiFrontend } from "@/lib/frontend";
import ClubCode from "./ClubCode";

const normalizar = (texto: string) => texto.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();

export default function TeamsList() {
    const [teams, setTeams] = useState<Team[]>([]);
    const [busqueda, setBusqueda] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function fetchTeams() {
            try {
                const response = await apiFrontend.get<Team[]>("/league/teams");
                setTeams(response.data);
            } catch (error) {
                console.error("Error fetching teams:", error);
            } finally {
                setLoading(false);
            }
        }
        fetchTeams();
    }, []);

    if (loading) return <p>Cargando equipos…</p>;

    const visibles = teams
        .filter((team) => normalizar(team.name).includes(normalizar(busqueda)))
        .sort((a, b) => a.name.localeCompare(b.name, "es"));

    return (
        <>
            <Form.Control
                type="search"
                size="lg"
                className="mb-4"
                style={{ maxWidth: "24rem" }}
                aria-label="Buscar equipo"
                placeholder="Buscar equipo"
                value={busqueda}
                onChange={(e) => setBusqueda(e.target.value)}
            />
            {visibles.length ? (
                <ul className="escudos">
                    {visibles.map((team) => (
                        <li key={team.id}>
                            <Link href={`/teams/${team.id}/players`}>
                                <ClubCode name={team.name} code={team.code} size="lg" decorative />
                                {team.name}
                            </Link>
                        </li>
                    ))}
                </ul>
            ) : (
                <p>No hay equipos que coincidan con la búsqueda.</p>
            )}
        </>
    );
}
