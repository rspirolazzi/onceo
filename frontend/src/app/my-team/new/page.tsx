'use client';
import React from "react";
import MyTeamForm from "@/components/MyTeamForm";
import { useRouter } from "next/navigation";
import { apiFrontend } from "@/lib/frontend"; // Assuming this is the correct import path
import { MyTeam } from "../../../../models/MyTeams";

export default function NewTeamPage() {
    const router = useRouter();

    const handleCancel = () => {
        router.push("/my-team");
    };

    const handleSave = async (data: MyTeam) => {
        try {
            console.log("Form data:", data);
            await apiFrontend.post("/my-team/teams", data);
            router.push("/my-team");
        } catch (error) {
            console.error("Error saving team:", error);
            // Optionally handle error (e.g., show a notification)
        }
    };

    return (
        <div style={{ maxWidth: "32rem" }}>
            <h1>Creá tu equipo</h1>
            <MyTeamForm onSave={handleSave} onCancel={handleCancel} />
        </div>
    );
}
