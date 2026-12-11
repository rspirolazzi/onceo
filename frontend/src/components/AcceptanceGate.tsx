'use client';
import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { useSession } from "next-auth/react";

/** Screens that need the current terms accepted. The profile only needs the account to exist. */
export function needsRegistration(path: string, registered: boolean, accepted: boolean) {
    if (path.startsWith("/my-team")) return !accepted;
    if (path.startsWith("/profile")) return !registered;
    return false;
}

export default function AcceptanceGate() {
    const { data: session, status } = useSession();
    const path = usePathname();
    const router = useRouter();

    useEffect(() => {
        if (status !== "authenticated") return;
        if (needsRegistration(path, session.user.registered, session.user.accepted)) router.replace("/auth/registro");
    }, [status, session, path, router]);

    return null;
}
