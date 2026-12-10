import PlayerStatistics from "@/components/PlayerStatistics";

export default function PlayerStatisticsPage({ params }: { params: { player_id: string } }) {
    const { player_id } = params;

    return (
        <div>
            {player_id && <PlayerStatistics playerId={player_id} />}
        </div>
    );
}
