'use client';
import { useEffect, useState } from "react";
import PlayerSymbol from "./PlayerSymbol";

const PHOTO_CHANGED = "onceo:photo-changed";

/** Tells every avatar on the screen to load the photo again */
export function announcePhotoChange() {
    window.dispatchEvent(new Event(PHOTO_CHANGED));
}

type Props = { hasPhoto: boolean; size?: "md" | "sm" };

/** The photo the user uploaded, or the generic symbol. Never Google's photo (FR-008). */
export default function Avatar({ hasPhoto, size = "md" }: Props) {
    const [version, setVersion] = useState(0);

    useEffect(() => {
        const reload = () => setVersion((current) => current + 1);
        window.addEventListener(PHOTO_CHANGED, reload);
        return () => window.removeEventListener(PHOTO_CHANGED, reload);
    }, []);

    if (!hasPhoto) return <PlayerSymbol size={size} />;
    return (
        // eslint-disable-next-line @next/next/no-img-element -- private photo served by our own route
        <img
            src={`/api/account/photo?v=${version}`}
            alt=""
            className={`player-symbol player-symbol-${size} avatar-photo`}
        />
    );
}
