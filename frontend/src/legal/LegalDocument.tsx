import type { ReactNode } from "react";
import moment from "moment";
import "moment/locale/es";
import { LEGAL_DATE, LEGAL_VERSION } from "./version";
import type { LegalOwner } from "./owner";

export type LegalSection = { id: string; title: string; content: ReactNode };

type Props = { title: string; owner: LegalOwner; sections: LegalSection[] };

export function Contact({ owner }: { owner: LegalOwner }) {
    return (
        <ul>
            <li>Responsable: {owner.name ?? "a completar"}</li>
            <li>
                Contacto:{" "}
                {owner.email ? <a href={`mailto:${owner.email}`}>{owner.email}</a> : "a completar"}
            </li>
            <li>Domicilio: {owner.address ?? "a completar"}</li>
        </ul>
    );
}

export default function LegalDocument({ title, owner, sections }: Props) {
    return (
        <article className="legal">
            <h1>{title}</h1>
            <p className="legal-version">
                Versión {LEGAL_VERSION}, vigente desde el {moment(LEGAL_DATE).locale("es").format("D [de] MMMM [de] YYYY")}.
            </p>
            {!owner.complete && (
                <p className="alert alert-warning" role="alert">
                    Texto incompleto: faltan los datos del responsable. No es la versión para publicar.
                </p>
            )}
            <nav aria-label="Contenido" className="legal-indice">
                <ol>
                    {sections.map(({ id, title }) => (
                        <li key={id}><a href={`#${id}`}>{title}</a></li>
                    ))}
                </ol>
            </nav>
            {sections.map(({ id, title, content }, index) => (
                <section key={id} id={id} aria-labelledby={`${id}-titulo`}>
                    <h2 id={`${id}-titulo`}>{index + 1}. {title}</h2>
                    {content}
                </section>
            ))}
        </article>
    );
}
