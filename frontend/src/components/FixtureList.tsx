'use client';
import { useEffect, useState } from 'react';
import moment from 'moment';
import { apiFrontend } from '@/lib/frontend';
import { Fixture, FixturePlayerStatistics } from '@/models/fixture';
import { estadoPartido, puesto } from '@/lib/etiquetas';
import { Card, CardBody, CardFooter, CardTitle, Image, Button, Collapse, Table } from 'react-bootstrap';

interface FixtureListProps {
    season: string;
}

const PlayerRating = ({ rating }: { rating: number }) => {
    if (rating <= 6) return null;

    let className = '';
    if (rating >= 7 && rating <= 8) className = 'calificacion calificacion-buena';
    else if (rating > 8 && rating <= 9) className = 'calificacion calificacion-muy-buena';
    else if (rating > 9) className = 'calificacion calificacion-excelente';

    return <span className={className}>{rating}</span>;
};

export default function FixtureList({ season }: FixtureListProps) {
    const [fixtures, setFixtures] = useState<Fixture[]>([]);
    const [loading, setLoading] = useState(true);
    const [openFixture, setOpenFixture] = useState<string | null>(null);

    useEffect(() => {
        async function fetchFixtures() {
            try {
                const response = await apiFrontend.get<Fixture[]>(`/league/fixtures/${season}`);
                setFixtures(response.data);
            } catch (error) {
                console.error('Error fetching fixtures:', error);
            } finally {
                setLoading(false);
            }
        }
        fetchFixtures();
    }, [season]);

    if (loading) return <p>Cargando partidos…</p>;

    const groupedFixtures = fixtures.reduce((acc, fixture) => {
        const round = fixture.league.round;
        const date = moment(fixture.fixture.date).format('YYYY-MM-DD');
        if (!acc[round]) acc[round] = {};
        if (!acc[round][date]) acc[round][date] = [];
        acc[round][date].push(fixture);
        return acc;
    }, {} as Record<string, Record<string, Fixture[]>>);

    const renderTeamLogo = (team: { logo: string; name: string }, stats: any, isHome: boolean) => {
        const renderCards = () => (
            stats && (
                <div className={isHome ? 'ms-2' : 'me-2'}>
                    {stats.players.some((player: any) => player.statistics[0].cards.yellow > 0) && <span className="tarjeta-amarilla" role="img" aria-label="Tarjetas amarillas del equipo" title="Tarjetas amarillas del equipo" />}
                    {stats.players.some((player: any) => player.statistics[0].cards.red > 0) && <span className="tarjeta-roja" role="img" aria-label="Tarjetas rojas del equipo" title="Tarjetas rojas del equipo" />}
                </div>
            )
        );

        return (
            <div className={`d-flex flex-row align-items-center ${isHome ? '' : 'flex-row-reverse'}`}>
                <Image
                    className="me-2"
                    rounded
                    fluid
                    style={{ height: '50px' }}
                    src={team.logo}
                    alt={team.name}
                    title={team.name}
                />
                {renderCards()}
            </div>
        );
    };

    const renderPlayerStatsTable = (playerStats: FixturePlayerStatistics, isSubstitute: boolean) => (
        <Table striped size="sm" responsive>
            <thead>
                <tr>
                    <th className="text-start">Jugador</th>
                    <th>Goles</th>
                    <th>Tarjetas</th>
                    <th>Calif.</th>
                </tr>
            </thead>
            <tbody>
                {playerStats.players
                    .filter((player) => player.statistics[0].games.substitute === isSubstitute && player.statistics[0].games.rating)
                    .map((player, index: number) => (
                        <tr key={index}>
                            <td className="text-start">
                                {player.statistics[0].games.number} - {player.player.name} ({puesto(player.statistics[0].games.position)})
                                {player.statistics[0].games.captain && <strong title="Capitán"> (C)</strong>}
                            </td>
                            <td>{player.statistics[0].goals.total}</td>
                            <td>
                                {player.statistics[0].cards.yellow > 0 && <span title={`Tarjetas amarillas: ${player.statistics[0].cards.yellow}`}>{Array.from({ length: player.statistics[0].cards.yellow }, (_, i) => <i key={i} className="tarjeta-amarilla" />)}</span>}
                                {player.statistics[0].cards.red > 0 && <span title={`Tarjetas rojas: ${player.statistics[0].cards.red}`}>{Array.from({ length: player.statistics[0].cards.red }, (_, i) => <i key={i} className="tarjeta-roja" />)}</span>}
                            </td>
                            <td>
                                <PlayerRating rating={player.statistics[0].games.rating || 0} />
                            </td>
                        </tr>
                    ))}
            </tbody>
        </Table>
    );

    return (
        <div>
            {Object.entries(groupedFixtures).map(([round, dates]) => (
                <Card key={round} className="my-4">
                    <CardBody>
                        <CardTitle className="text-center">
                            <h3>{round.replace(/^.*?(\d+)$/, 'Fecha $1')}</h3>
                        </CardTitle>
                        {Object.entries(dates).map(([date, fixtures]) => (
                            <div key={date} className="text-center mb-5 mx-auto" style={{ maxWidth: "52rem" }}>
                                <h4 className="h5 mb-3">{moment(date).format('dddd D [de] MMMM [del] YYYY')}</h4>
                                {fixtures.map((fixture) => (
                                    <Card key={fixture._id} className="mb-2">
                                        <CardBody>
                                            <div className="d-flex justify-content-between align-items-center">
                                                {renderTeamLogo(fixture.teams.home, fixture.players_statistics?.[0], true)}
                                                <div className="d-flex flex-column">
                                                    <div className="d-flex flex-row justify-content-center align-items-center">
                                                        <div className="fs-1 fw-bold">{fixture.goals.home}</div>
                                                        <div className="fs-2 mx-2">-</div>
                                                        <div className="fs-1 fw-bold">{fixture.goals.away}</div>
                                                    </div>
                                                    <div className="text-info fw-bold">{moment(fixture.fixture.date).format('HH:mm')} h</div>
                                                </div>
                                                {renderTeamLogo(fixture.teams.away, fixture.players_statistics?.[1], false)}
                                            </div>
                                            <Button
                                                id={`btn_${fixture.fixture.id}`}
                                                disabled={!fixture.players_statistics?.length}
                                                variant="link"
                                                className="mt-2"
                                                onClick={() => setOpenFixture(openFixture === fixture._id ? null : fixture._id)}
                                                aria-controls={`collapse-${fixture._id}`}
                                                aria-expanded={openFixture === fixture._id}
                                            >
                                                {openFixture === fixture._id ? "Ocultar estadísticas" : "Ver estadísticas"}
                                            </Button>
                                            <Collapse in={openFixture === fixture._id}>
                                                <div id={`collapse-${fixture._id}`} className="mt-3">
                                                    <div className="row g-4">
                                                        {fixture.players_statistics?.map((playerStat, index) => (
                                                            <div className="col-lg-6" key={index}>
                                                                <h5>{playerStat.team.name}</h5>
                                                                {renderPlayerStatsTable(playerStat, false)}
                                                                <h6>Suplentes</h6>
                                                                {renderPlayerStatsTable(playerStat, true)}
                                                            </div>
                                                        ))}
                                                    </div>
                                                </div>
                                            </Collapse>
                                        </CardBody>
                                        <CardFooter>
                                            <div className="fs-6 fw-light">
                                                {fixture.fixture.venue.name} ({fixture.fixture.venue.city})
                                            </div>
                                            <div>
                                                <small>{estadoPartido(fixture.fixture.status.short)}</small>
                                            </div>
                                        </CardFooter>
                                    </Card>
                                ))}
                            </div>
                        ))}
                    </CardBody>
                </Card>
            ))}
        </div>
    );
}