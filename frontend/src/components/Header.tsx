'use client';
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Nav, NavDropdown } from "react-bootstrap";
import { useSession, signOut } from "next-auth/react";
import Avatar from "./Avatar";

const ENLACES = [
    { href: "/", texto: "Inicio", activo: (ruta: string) => ruta === "/" },
    { href: "/teams", texto: "Equipos", activo: (ruta: string) => ruta.startsWith("/teams") },
    { href: "/fixtures/2023", texto: "Fixture 2023", activo: (ruta: string) => ruta.startsWith("/fixtures") },
    { href: "/rules", texto: "Reglas", activo: (ruta: string) => ruta.startsWith("/rules") },
];

export default function Header() {
    const { data: session } = useSession(); // Obtiene el estado de la sesión
    const ruta = usePathname();

    return (
        <header className="d-flex flex-wrap align-items-center justify-content-between gap-3 py-3">
            <Link href="/" aria-label="Onceo, inicio">
                <img src="/brand/onceo-isologotipo.svg" alt="Onceo" height={30} />
            </Link>
            <Nav as="nav" aria-label="Principal" className="align-items-center">
                {ENLACES.map(({ href, texto, activo }) => (
                    <Nav.Link
                        key={href}
                        as={Link}
                        href={href}
                        active={activo(ruta)}
                        aria-current={activo(ruta) ? "page" : undefined}
                    >
                        {texto}
                    </Nav.Link>
                ))}

                {session ? (
                    // Menú desplegable para usuarios logueados
                    <NavDropdown
                        align="end"
                        title={
                            <span className="d-inline-flex align-items-center gap-2">
                                <Avatar hasPhoto={session.user.hasPhoto} size="sm" />
                                Tu cuenta
                            </span>
                        }
                        id="user-menu"
                    >
                        {session.user.accepted ? (
                            <NavDropdown.Item as={Link} href="/my-team">Mis equipos</NavDropdown.Item>
                        ) : (
                            <NavDropdown.Item as={Link} href="/auth/registro">Completá tu registro</NavDropdown.Item>
                        )}
                        {session.user.registered && <NavDropdown.Item as={Link} href="/profile">Perfil</NavDropdown.Item>}
                        <NavDropdown.Divider />
                        <NavDropdown.Item onClick={() => signOut({ callbackUrl: "/" })}>Salir</NavDropdown.Item>
                    </NavDropdown>
                ) : (
                    // Opción de login para usuarios no logueados
                    <Nav.Link as={Link} href="/auth/login" active={ruta.startsWith("/auth")}>Ingresar</Nav.Link>
                )}
            </Nav>
        </header>
    );
}
