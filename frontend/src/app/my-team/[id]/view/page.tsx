import React from "react";
import MyTeamView from "@/components/MyTeamView";

export default async function TeamViewPage({ params, }: { params: Promise<{ id: string }> }) {
    const { id } = await params
    return <MyTeamView teamId={id} />;
}
