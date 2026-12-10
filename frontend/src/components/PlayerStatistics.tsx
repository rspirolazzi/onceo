'use client';
import { useEffect, useState } from "react";
import { apiFrontend } from "@/lib/frontend";
import { Player } from "@/models/players";
import { estadistica, puesto } from "@/lib/etiquetas";
import { Tabs, Tab, Image, Card, CardBody, CardTitle } from "react-bootstrap";

const CATEGORIAS: Record<string, string> = {
    games: "Partidos",
    substitutes: "Cambios",
    shots: "Disparos",
    goals: "Goles",
    passes: "Pases",
    tackles: "Quites",
    duels: "Duelos",
    dribbles: "Gambetas",
    fouls: "Faltas",
    cards: "Tarjetas",
    penalty: "Penales",
};

const mostrar = (clave: string, valor: any) => {
    if (valor === null || valor === undefined) return "–";
    if (typeof valor === "boolean") return valor ? "Sí" : "No";
    if (clave === "position") return puesto(valor);
    if (clave === "rating") return Number(valor).toFixed(2);
    return valor;
};

function StatisticCard({ statKey, statData }: { statKey: string; statData: any }) {
    return (
        <Card className="h-100">
            <CardBody>
                <CardTitle as="h3" className="h5">{CATEGORIAS[statKey] ?? statKey}</CardTitle>
                <dl className="estadisticas">
                    {Object.keys(statData).map((key) => (
                        <div key={key}>
                            <dt>{estadistica(key)}</dt>
                            <dd>{mostrar(key, statData[key])}</dd>
                        </div>
                    ))}
                </dl>
            </CardBody>
        </Card>
    );
}

function TabContent({ stat }: { stat: any }) {
    return (
        <div className="row g-3 pt-3">
            {Object.keys(stat)
                .filter((key) => key !== 'team' && key !== 'league')
                .map((key) => (
                    <div className="col-md-6 col-xl-4" key={key}>
                        <StatisticCard statKey={key} statData={stat[key]} />
                    </div>
                ))}
        </div>
    );
}

export default function PlayerStatistics({ playerId }: { playerId: string }) {
    const [player, setPlayer] = useState<Player | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        let isMounted = true;
        async function fetchPlayer() {
            try {
                const res = await apiFrontend.get<Player>(`/league/players/${playerId}`);
                if (isMounted) setPlayer(res.data);
            } catch (error) {
                console.error("Failed to fetch player data:", error);
            } finally {
                if (isMounted) setLoading(false);
            }
        }
        fetchPlayer();
        return () => {
            isMounted = false;
        };
    }, [playerId]);

    if (loading) return <p className="pt-4">Cargando estadísticas…</p>;

    if (!player?.statistics) return <p className="pt-4">Este jugador no tiene estadísticas.</p>;

    return (
        <div>
            <h1 className="d-flex align-items-center gap-3">
                <img className="foto-jugador" src={player.photo} alt="" />
                {player.firstname} {player.lastname}
            </h1>
            <Tabs defaultActiveKey={0} id="player-statistics-tabs">
                {Object.values(player.statistics).map((stat, index) => (
                    <Tab
                        key={index}
                        eventKey={index}
                        title={
                            <div>
                                <div>
                                    <span className="fw-light fs-6">{`${stat.team.name} - ${stat.league.name}`}</span>
                                    {stat.league.logo && <Image fluid src={stat.league.logo} alt="" className="ms-2" style={{ height: "20px" }} />}
                                </div>
                                <div>
                                    <small>({stat.league.season})</small>
                                </div>
                            </div>
                        }
                    >
                        <TabContent stat={stat} />
                    </Tab>
                ))}
            </Tabs>
        </div>
    );
}
