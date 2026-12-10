import PlayersList from "@/components/PlayersList";

export default async function PlayersPage({ params, }: { params: Promise<{ team_id: string }> }) {
    const { team_id } = await params
    return <PlayersList teamId={team_id} />;
}
