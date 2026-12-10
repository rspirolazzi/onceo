import Link from "next/link";

export default function Footer() {
    return (
        <footer className="pie">
            <div className="container">
                <img src="/brand/onceo-isologotipo-negativo.svg" alt="Onceo" height={28} />
                <nav aria-label="Pie de página">
                    <Link href="/teams">Equipos</Link>
                    <Link href="/fixtures/2023">Fixture 2023</Link>
                    <Link href="/rules">Reglas</Link>
                </nav>
                <p>&copy; {new Date().getFullYear()} Onceo. Todos los derechos reservados.</p>
            </div>
        </footer>
    );
}
