// Identifies a club by its abbreviation, in Onceo's colors. Never shows a crest (constitution VIII).

const fromName = (name: string) =>
    name.normalize("NFD").replace(/[^A-Za-z]/g, "").slice(0, 3).toUpperCase();

type Props = {
    name: string;
    code?: string | null;
    size?: "md" | "lg";
    /** The name is already written next to it: the badge is only decorative. */
    decorative?: boolean;
};

export default function ClubCode({ name, code, size = "md", decorative = false }: Props) {
    const text = code?.trim() || fromName(name);
    if (decorative) {
        return <span className={`club-code club-code-${size}`} aria-hidden="true">{text}</span>;
    }
    return (
        <span className={`club-code club-code-${size}`} title={name}>
            <span aria-hidden="true">{text}</span>
            <span className="visually-hidden">{name}</span>
        </span>
    );
}
