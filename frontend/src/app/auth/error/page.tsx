'use client';

export default function AuthErrorPage() {
    return (
        <div className="container py-5">
            <h1 className="text-center">No pudimos iniciar tu sesión</h1>
            <p className="text-center">
                Hubo un problema con tu cuenta. Probá de nuevo en unos minutos.
            </p>
        </div>
    );
}
