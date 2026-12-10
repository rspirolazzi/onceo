import React from "react";
import MyTeamManager from "@/components/MyTeamManager";

export default async function ManageTeamPage({ params, }: { params: Promise<{ id: string }> }) {
    const { id } = await params
    return <MyTeamManager teamId={id} />
}
