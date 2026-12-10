'use client';
import { signIn } from "next-auth/react";
import { Button } from "react-bootstrap";

export default function LoginPage() {
    const handleLogin = async (provider: string) => {
        try {
            await signIn(provider);
        } catch (e: any) {
            console.error("Error during login:", e);
            debugger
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
                <Button
                    variant='primary' size='lg' className=" mb-3"
                    onClick={() => handleLogin("google")}
                >
                    Ingresar con Google
                </Button>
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
