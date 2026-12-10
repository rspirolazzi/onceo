import FixtureList from '@/components/FixtureList';

export default async function FixturesPage({ params, }: { params: Promise<{ season: string }> }) {
    const { season } = await params

    return (
        <div>
            <h1>Fixture {season}</h1>
            <FixtureList season={season} />
        </div>
    );
}
