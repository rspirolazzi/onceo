// Generic player symbol with the position. Never a photo of the player (constitution VIII).
// Decorative: the player's name is always written next to it.

const SHORT: Record<string, string> = {
    Goalkeeper: "ARQ", Defender: "DEF", Midfielder: "MED", Attacker: "DEL",
    G: "ARQ", D: "DEF", M: "MED", F: "DEL",
};

type Props = { position?: string | null; size?: "md" | "sm" };

export default function PlayerSymbol({ position, size = "md" }: Props) {
    const text = position ? SHORT[position] : undefined;
    return (
        <span className={`player-symbol player-symbol-${size}`} aria-hidden="true">
            {text ?? (
                <svg viewBox="0 0 24 24" width="60%" height="60%" focusable="false">
                    <circle cx="12" cy="7.5" r="4" fill="currentColor" />
                    <path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8z" fill="currentColor" />
                </svg>
            )}
        </span>
    );
}
