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
                    <Link href="/legal/terminos">Términos y condiciones</Link>
                    <Link href="/legal/privacidad">Privacidad y uso de datos</Link>
                </nav>
                <p className="pie-aviso">
                    Onceo es un juego independiente, sin relación con clubes, ligas, asociaciones ni jugadores.
                </p>
                <p>&copy; {new Date().getFullYear()} Onceo. Todos los derechos reservados.</p>
            </div>
        </footer>
    );
}
