'use client';
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { signOut, useSession } from "next-auth/react";
import { Button, Form } from "react-bootstrap";
import { apiFrontend } from "@/lib/frontend";
import { LEGAL_VERSION } from "@/legal/version";
import type { Account } from "@/models/user";

type Errors = Partial<Record<"name" | "age" | "accepted" | "form", string>>;

export function validate(name: string, age: string, accepted: boolean): Errors {
    const errors: Errors = {};
    const trimmed = name.trim();
    if (!trimmed) errors.name = "Escribí tu nombre.";
    else if (trimmed.length > 60) errors.name = "El nombre puede tener hasta 60 caracteres.";
    if (!/^\d{1,3}$/.test(age.trim()) || Number(age) > 120) errors.age = "Indicá tu edad, entre 0 y 120 años.";
    if (!accepted) errors.accepted = "Para jugar tenés que aceptar los términos y la política de privacidad.";
    return errors;
}

/** Shown after Google sign-in: the account is created only when this form is sent (FR-004). */
export default function RegisterForm() {
    const { data: session, status, update } = useSession();
    const router = useRouter();
    const [name, setName] = useState("");
    const [age, setAge] = useState("");
    const [accepted, setAccepted] = useState(false);
    const [errors, setErrors] = useState<Errors>({});
    const [sending, setSending] = useState(false);
    const [existing, setExisting] = useState<Account | null>(null);

    useEffect(() => {
        if (status === "unauthenticated") router.replace("/auth/login");
        if (status !== "authenticated") return;
        if (session.user.accepted) {
            router.replace("/my-team");
            return;
        }
        setName((current) => current || session.user.name || "");
        if (!session.user.registered) return;
        // An account from before the terms, or one that must accept a new version: show its data
        apiFrontend.get<Account>("/users/me").then(({ data }) => {
            setExisting(data);
            setName(data.name ?? "");
            setAge(data.age === undefined ? "" : String(data.age));
        }).catch(() => {});
    }, [status, session, router]);

    if (status !== "authenticated" || session.user.accepted) return <p>Cargando…</p>;

    const submit = async (event: React.FormEvent) => {
        event.preventDefault();
        const found = validate(name, age, accepted);
        setErrors(found);
        if (Object.keys(found).length) return;
        setSending(true);
        try {
            await apiFrontend.post("/users/me", { name: name.trim(), age: Number(age), accepted_version: LEGAL_VERSION });
            await update();
            router.replace("/my-team");
        } catch {
            setErrors({ form: "No pudimos guardar tus datos. Probá de nuevo en unos minutos." });
            setSending(false);
        }
    };

    const isUpdate = Boolean(existing?.acceptance);

    return (
        <div style={{ maxWidth: "36rem" }}>
            <h1>{isUpdate ? "Actualizamos los términos" : "Completá tu registro"}</h1>
            <p>
                {isUpdate
                    ? "Para seguir usando tus equipos, leé y aceptá la versión nueva."
                    : "Antes de crear tu cuenta necesitamos tu edad y que aceptes cómo funciona Onceo. Hasta que no envíes este formulario no guardamos ningún dato."}
            </p>
            <Form noValidate onSubmit={submit}>
                <Form.Group className="mb-3" controlId="registro-email">
                    <Form.Label>Email</Form.Label>
                    <Form.Control type="email" value={session.user.email ?? ""} readOnly plaintext />
                </Form.Group>
                <Form.Group className="mb-3" controlId="registro-nombre">
                    <Form.Label>Nombre</Form.Label>
                    <Form.Control
                        value={name}
                        maxLength={60}
                        isInvalid={Boolean(errors.name)}
                        onChange={(event) => setName(event.target.value)}
                    />
                    <Form.Control.Feedback type="invalid">{errors.name}</Form.Control.Feedback>
                </Form.Group>
                <Form.Group className="mb-3" controlId="registro-edad" style={{ maxWidth: "10rem" }}>
                    <Form.Label>Edad</Form.Label>
                    <Form.Control
                        type="number"
                        inputMode="numeric"
                        min={0}
                        max={120}
                        value={age}
                        isInvalid={Boolean(errors.age)}
                        onChange={(event) => setAge(event.target.value)}
                    />
                    <Form.Control.Feedback type="invalid">{errors.age}</Form.Control.Feedback>
                </Form.Group>
                <Form.Group className="mb-4" controlId="registro-acepto">
                    <Form.Check
                        type="checkbox"
                        checked={accepted}
                        isInvalid={Boolean(errors.accepted)}
                        onChange={(event) => setAccepted(event.target.checked)}
                        label={
                            <>
                                Leí y acepto los{" "}
                                <Link href="/legal/terminos" target="_blank">términos y condiciones</Link> y la{" "}
                                <Link href="/legal/privacidad" target="_blank">política de privacidad</Link>.
                            </>
                        }
                        feedback={errors.accepted}
                        feedbackType="invalid"
                    />
                </Form.Group>
                {errors.form && <p className="text-danger" role="alert">{errors.form}</p>}
                <div className="d-flex flex-wrap gap-2">
                    <Button type="submit" variant="primary" disabled={sending}>
                        {isUpdate ? "Aceptar y seguir" : "Crear mi cuenta"}
                    </Button>
                    <Button variant="outline-dark" onClick={() => signOut({ callbackUrl: "/" })} disabled={sending}>
                        Cancelar
                    </Button>
                </div>
            </Form>
        </div>
    );
}
