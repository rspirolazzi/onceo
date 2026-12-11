'use client';
import React, { useEffect, useState } from "react";
import { apiFrontend } from "@/lib/frontend";
import { Player } from "@/models/players";
import { Modal, Button } from "react-bootstrap";
import TableItems from "./TableItems";
import { ColumnDef } from "@tanstack/react-table";
import PlayerSymbol from "./PlayerSymbol";

type PlayerSelectProps = {
    position: "Goalkeeper" | "Defender" | "Midfielder" | "Attacker";
    excludeIds: number[]; // Jugadores que ya están en el plantel
    onAdd: (selectedPlayers: Player[]) => void;
    title: string;
    selectionLimit: number;
};

const columns: ColumnDef<Player>[] = [
    {
        accessorKey: "name",
        header: "Jugador",
        cell: ({ row }) => (
            <div className="d-flex align-items-center gap-3">
                <PlayerSymbol position={row.original.statistics?.[0]?.games?.position} size="sm" />
                {row.original.name}
            </div>
        ),
    },
    { id: "equipo", header: "Equipo", accessorFn: (player) => player.statistics[0].team.name },
    { accessorKey: "age", header: "Edad", filterFn: "includesString" },
    { id: "minutos", header: "Minutos", accessorFn: (player) => player.statistics[0].games.minutes ?? 0, enableColumnFilter: false },
];

export default function PlayerSelect({ position, excludeIds, onAdd, title, selectionLimit }: PlayerSelectProps) {
    const [players, setPlayers] = useState<Player[]>([]);
    const [selectedPlayers, setSelectedPlayers] = useState<Player[]>([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);

    useEffect(() => {
        async function fetchPlayers() {
            try {
                setLoading(true);
                const response = await apiFrontend.get<Player[]>("/my-team/players", { params: { position } });
                const data = Array.isArray(response.data) ? response.data : [];
                setPlayers(data.filter((player) => !excludeIds.includes(player.id)));
            } catch (error) {
                console.error("Error fetching players:", error);
            } finally {
                setLoading(false);
            }
        }
        setSelectedPlayers([]);
        if (showModal) {
            fetchPlayers();
        } else {
            setPlayers([]);
        }
    }, [showModal]);

    const handleRowSelect = (player: Player) => {
        setSelectedPlayers((prev) => {
            if (prev.some((p) => p.id === player.id)) return prev.filter((p) => p.id !== player.id);
            return prev.length < selectionLimit ? [...prev, player] : prev;
        });
    };

    const handleAdd = () => {
        onAdd(selectedPlayers);
        setShowModal(false);
    };

    return (
        <>
            <Button variant="outline-dark" onClick={() => setShowModal(true)}>{title}</Button>
            <Modal size="lg" scrollable show={showModal} onHide={() => setShowModal(false)}>
                <Modal.Header closeButton closeLabel="Cerrar">
                    <Modal.Title>{title}</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    {loading ? (
                        <p>Cargando jugadores…</p>
                    ) : (
                        <TableItems
                            selectionLimit={selectionLimit}
                            cols={columns}
                            data={players}
                            onRowSelect={handleRowSelect}
                            selectedRowIds={selectedPlayers.map((p) => String(p.id))}
                        />
                    )}
                </Modal.Body>
                <Modal.Footer>
                    <span className="me-auto" aria-live="polite">
                        Elegidos: {selectedPlayers.length} de {selectionLimit}
                    </span>
                    <Button variant="outline-dark" onClick={() => setShowModal(false)}>Cancelar</Button>
                    <Button variant="primary" onClick={handleAdd} disabled={!selectedPlayers.length}>Agregar</Button>
                </Modal.Footer>
            </Modal>
        </>
    );
}
