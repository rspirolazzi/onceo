'use client';
import React, { useEffect, useState } from "react";
import { Player } from "@/models/players";
import { Team } from "@/models/teams";
import { apiFrontend } from "@/lib/frontend";
import { ColumnDef } from "@tanstack/react-table";
import TableItems from "./TableItems";
import Link from "next/link";

type PlayersListProps = {
    teamId: string;
};

const columns: ColumnDef<Player>[] = [
    {
        accessorKey: "photo",
        header: "Foto",
        enableColumnFilter: false,
        enableSorting: false,
        cell: ({ row }) => <img className="foto-jugador" src={row.original.photo} alt="" loading="lazy" />,
    },
    {
        id: "nombre",
        header: "Jugador",
        accessorFn: (player) => `${player.firstname} ${player.lastname}`,
        cell: ({ row, getValue }) => (
            <Link href={`/teams/${row.original.team_id}/players/${row.original.id}/statistics`}>
                {getValue() as string}
            </Link>
        ),
    },
    { accessorKey: "age", header: "Edad", filterFn: "includesString" },
    { accessorKey: "nationality", header: "Nacionalidad" },
    {
        id: "estado",
        header: "Estado",
        accessorFn: (player) => (player.injured ? "Lesionado" : "Disponible"),
    },
];

export default function PlayersList({ teamId }: PlayersListProps) {
    const [players, setPlayers] = useState<Player[]>([]);
    const [team, setTeam] = useState<Team>();
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function fetchPlayers() {
            try {
                const [playersResponse, teamsResponse] = await Promise.all([
                    apiFrontend.get<Player[]>(`/league/teams/${teamId}/players`),
                    apiFrontend.get<Team[]>("/league/teams"),
                ]);
                setPlayers(playersResponse.data);
                setTeam(teamsResponse.data.find(({ id }) => String(id) === teamId));
            } catch (error) {
                console.error("Error fetching players:", error);
            } finally {
                setLoading(false);
            }
        }
        fetchPlayers();
    }, [teamId]);

    return (
        <>
            <h1 className="d-flex align-items-center gap-3">
                {team && <img src={team.logo} alt="" style={{ height: "1.4em" }} />}
                {team?.name ?? "Plantel"}
            </h1>
            {loading ? <p>Cargando jugadores…</p> : <TableItems cols={columns} data={players} />}
        </>
    );
}
