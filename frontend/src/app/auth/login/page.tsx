'use client';
import { useEffect, useState } from "react";
import { signIn } from "next-auth/react";
import { Button } from "react-bootstrap";

export default function LoginPage() {
    const [googleAvailable, setGoogleAvailable] = useState(true);

    useEffect(() => {
        // getProviders() returns null both for an empty list and for a failed request.
        // If the request fails, keep the button so the user can still try.
        fetch("/api/auth/providers")
            .then((response) => (response.ok ? response.json() : Promise.reject(response.status)))
            .then((providers) => setGoogleAvailable("google" in providers))
            .catch((error) => console.error("Could not read the sign-in providers:", error));
    }, []);

    const handleLogin = async (provider: string) => {
        try {
            // Back from Google, the registration form asks for age and acceptance if needed
            await signIn(provider, { callbackUrl: "/auth/registro" });
        } catch (e: any) {
            console.error("Error during login:", e);
        }
    };

    return (
        <div className="container py-5">
            <h1 className="text-center mb-4">Ingresá y armá tu once</h1>
            <div className="d-flex flex-column align-items-center">
                {/*<Button
                    variant='primary' className=" mb-3"
                    onClick={() => handleLogin("email")}
                >
                    Iniciar sesión con Email
                </Button>*/}
                {googleAvailable ? (
                    <Button
                        variant='primary' size='lg' className=" mb-3"
                        onClick={() => handleLogin("google")}
                    >
                        Ingresar con Google
                    </Button>
                ) : (
                    <p role="status">El ingreso con Google no está configurado.</p>
                )}
                {/*<Button
                    variant='primary' className=""
                    onClick={() => handleLogin("facebook")}
                >
                    Iniciar sesión con Facebook
                </Button>*/}
            </div>
        </div>
    );
}
