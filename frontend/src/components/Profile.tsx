'use client';

import moment from "moment";
import "moment/locale/es";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Alert, Button, Card, Form, Modal } from "react-bootstrap";
import { signOut, useSession } from "next-auth/react";
import { apiFrontend } from "@/lib/frontend";
import { validate } from "./RegisterForm";
import Avatar, { announcePhotoChange } from "./Avatar";
import type { Account } from "@/models/user";

const PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"];
const PHOTO_MAX_BYTES = 2 * 1024 * 1024;

export function photoProblem(file: File): string | null {
    if (!PHOTO_TYPES.includes(file.type)) return "La foto tiene que ser JPG, PNG o WebP.";
    if (file.size > PHOTO_MAX_BYTES) return "La foto puede pesar hasta 2 MB.";
    return null;
}

const PHOTO_ERRORS: Record<number, string> = {
    413: "La foto puede pesar hasta 2 MB.",
    415: "La foto tiene que ser JPG, PNG o WebP.",
    422: "No pudimos abrir la foto. Probá con otra.",
};

async function send(method: "PUT" | "DELETE", url: string, body?: Blob) {
    return fetch(url, { method, body, headers: body ? { "Content-Type": body.type } : undefined });
}

export default function Profile() {
    const { update } = useSession();
    const [account, setAccount] = useState<Account | null>(null);
    const [loading, setLoading] = useState(true);
    const [name, setName] = useState("");
    const [age, setAge] = useState("");
    const [errors, setErrors] = useState<{ name?: string; age?: string }>({});
    const [notice, setNotice] = useState<{ variant: "success" | "danger"; text: string } | null>(null);
    const [busy, setBusy] = useState(false);
    const [confirming, setConfirming] = useState(false);
    const fileInput = useRef<HTMLInputElement>(null);

    const show = (data: Account) => {
        setAccount(data);
        setName(data.name ?? "");
        setAge(data.age === undefined ? "" : String(data.age));
    };

    useEffect(() => {
        async function fetchAccount() {
            try {
                show((await apiFrontend.get<Account>("/users/me")).data);
            } catch {
                setAccount(null);
            }
            setLoading(false);
        }
        fetchAccount();
    }, []);

    if (loading) return <p className="pt-4">Cargando perfil…</p>;
    if (!account) return <p className="pt-4">No iniciaste sesión.</p>;

    const save = async (event: React.FormEvent) => {
        event.preventDefault();
        const { name: nameError, age: ageError } = validate(name, age, true);
        setErrors({ name: nameError, age: ageError });
        if (nameError || ageError) return;
        setBusy(true);
        try {
            show((await apiFrontend.patch<Account>("/users/me", { name: name.trim(), age: Number(age) })).data);
            await update();
            setNotice({ variant: "success", text: "Guardamos tus datos." });
        } catch {
            setNotice({ variant: "danger", text: "No pudimos guardar tus datos. Probá de nuevo." });
        }
        setBusy(false);
    };

    const changePhoto = async (file: File | undefined) => {
        if (!file) return;
        const problem = photoProblem(file);
        if (problem) {
            setNotice({ variant: "danger", text: problem });
            return;
        }
        await photoRequest("PUT", file, "Subimos tu foto.");
    };

    const photoRequest = async (method: "PUT" | "DELETE", file: File | undefined, done: string) => {
        setBusy(true);
        const response = await send(method, "/api/account/photo", file).catch(() => null);
        if (response?.status === 204) {
            setAccount({ ...account, has_photo: method === "PUT" });
            await update();
            announcePhotoChange();
            setNotice({ variant: "success", text: done });
        } else {
            setNotice({ variant: "danger", text: (response && PHOTO_ERRORS[response.status]) ?? "No pudimos cambiar la foto. Probá de nuevo." });
        }
        if (fileInput.current) fileInput.current.value = "";
        setBusy(false);
    };

    const deleteAccount = async () => {
        setBusy(true);
        const response = await fetch("/api/account", { method: "DELETE" }).catch(() => null);
        if (response?.status === 204) {
            await signOut({ callbackUrl: "/" });
            return;
        }
        setConfirming(false);
        setNotice({ variant: "danger", text: "No pudimos borrar todo. Tu cuenta sigue: probá de nuevo en unos minutos." });
        setBusy(false);
    };

    const acceptance = account.acceptance;

    return (
        <div style={{ maxWidth: "40rem" }}>
            <h1>Tu perfil</h1>
            {notice && (
                <Alert variant={notice.variant} onClose={() => setNotice(null)} dismissible>
                    {notice.text}
                </Alert>
            )}

            <Card className="mb-4">
                <Card.Body className="d-flex flex-wrap align-items-center gap-3">
                    <Avatar hasPhoto={account.has_photo} />
                    <div className="flex-grow-1">
                        <p className="h4 mb-1">{account.name}</p>
                        <p className="mb-0">{account.email}</p>
                        {account.age !== undefined && <p className="mb-0">{account.age} años</p>}
                    </div>
                    <div className="d-flex flex-wrap gap-2">
                        <Form.Label htmlFor="perfil-foto" className="btn btn-outline-dark mb-0">
                            {account.has_photo ? "Cambiar foto" : "Subir foto"}
                        </Form.Label>
                        <input
                            ref={fileInput}
                            id="perfil-foto"
                            type="file"
                            accept={PHOTO_TYPES.join(",")}
                            className="visually-hidden"
                            disabled={busy}
                            onChange={(event) => changePhoto(event.target.files?.[0])}
                        />
                        {account.has_photo && (
                            <Button variant="outline-dark" disabled={busy} onClick={() => photoRequest("DELETE", undefined, "Quitamos tu foto.")}>
                                Quitar foto
                            </Button>
                        )}
                    </div>
                </Card.Body>
                <Card.Footer className="small">
                    La foto es opcional: JPG, PNG o WebP de hasta 2 MB. La achicamos y le quitamos los datos
                    ocultos, como la ubicación. Solo la ves vos.
                </Card.Footer>
            </Card>

            <h2 className="h4">Tus datos</h2>
            <Form noValidate onSubmit={save} className="mb-4">
                <Form.Group className="mb-3" controlId="perfil-nombre">
                    <Form.Label>Nombre</Form.Label>
                    <Form.Control value={name} maxLength={60} isInvalid={Boolean(errors.name)} onChange={(e) => setName(e.target.value)} />
                    <Form.Control.Feedback type="invalid">{errors.name}</Form.Control.Feedback>
                </Form.Group>
                <Form.Group className="mb-3" controlId="perfil-edad" style={{ maxWidth: "10rem" }}>
                    <Form.Label>Edad</Form.Label>
                    <Form.Control type="number" inputMode="numeric" min={0} max={120} value={age} isInvalid={Boolean(errors.age)} onChange={(e) => setAge(e.target.value)} />
                    <Form.Control.Feedback type="invalid">{errors.age}</Form.Control.Feedback>
                </Form.Group>
                <Button type="submit" disabled={busy}>Guardar cambios</Button>
            </Form>

            <h2 className="h4">Términos</h2>
            <p>
                {acceptance
                    ? `Aceptaste la versión ${acceptance.version} el ${moment(acceptance.accepted_at).locale("es").format("D [de] MMMM [de] YYYY")}.`
                    : "Todavía no aceptaste los términos."}{" "}
                <Link href="/legal/terminos">Términos y condiciones</Link> ·{" "}
                <Link href="/legal/privacidad">Privacidad y uso de datos</Link>
            </p>

            <h2 className="h4">Borrar tu cuenta</h2>
            <p>Se borran tus datos, tu foto y todos tus equipos. No se puede deshacer.</p>
            <Button variant="outline-danger" disabled={busy} onClick={() => setConfirming(true)}>
                Borrar mi cuenta
            </Button>

            <Modal show={confirming} onHide={() => setConfirming(false)} centered>
                <Modal.Header closeButton>
                    <Modal.Title>¿Borrar tu cuenta?</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <p>Vamos a borrar:</p>
                    <ul>
                        <li>tu nombre, edad y email;</li>
                        <li>tu foto, si subiste una;</li>
                        <li>todos tus equipos y sus planteles.</li>
                    </ul>
                    <p className="mb-0">No se puede deshacer. Si después volvés a entrar con Google, empezás de cero.</p>
                </Modal.Body>
                <Modal.Footer>
                    <Button variant="outline-dark" onClick={() => setConfirming(false)} disabled={busy}>Cancelar</Button>
                    <Button variant="danger" onClick={deleteAccount} disabled={busy}>Sí, borrar todo</Button>
                </Modal.Footer>
            </Modal>
        </div>
    );
}
