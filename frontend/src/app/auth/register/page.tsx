'use client';
import { useState } from "react";
import { signIn } from "next-auth/react";

export default function RegisterPage() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const handleRegister = async (e: React.FormEvent) => {
        e.preventDefault();
        // Implement your registration logic here (e.g., call an API to create a user)
        console.log("Registering user:", { email, password });
        await signIn("email", { email });
    };

    return (
        <div className="container py-5">
            <h1 className="text-center mb-4">Registrarse</h1>
            <form onSubmit={handleRegister} className="d-flex flex-column align-items-center">
                <div className="mb-3 w-50">
                    <label htmlFor="email" className="form-label">Email</label>
                    <input
                        type="email"
                        id="email"
                        className="form-control"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                </div>
                <div className="mb-3 w-50">
                    <label htmlFor="password" className="form-label">Contraseña</label>
                    <input
                        type="password"
                        id="password"
                        className="form-control"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                    />
                </div>
                <button type="submit" className="btn btn-primary">Registrarse</button>
            </form>
        </div>
    );
}
