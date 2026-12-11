import Link from "next/link";
import { Contact, type LegalSection } from "./LegalDocument";
import type { LegalOwner } from "./owner";

export const termsSections = (owner: LegalOwner): LegalSection[] => [
    {
        id: "responsable",
        title: "Quién es responsable",
        content: (
            <>
                <p>Onceo es un juego de fútbol de fantasía sobre la liga argentina. Lo ofrece y responde por él:</p>
                <Contact owner={owner} />
                <p>Para cualquier consulta o reclamo, escribí al contacto de arriba.</p>
            </>
        ),
    },
    {
        id: "gratuito",
        title: "Un juego gratuito",
        content: (
            <p>
                Onceo es gratuito. No tiene publicidad, no tiene premios en dinero ni en especie y no admite
                apuestas de ningún tipo. Se juega solo por diversión.
            </p>
        ),
    },
    {
        id: "independiente",
        title: "Un juego independiente",
        content: (
            <p>
                Onceo no tiene relación con clubes, ligas, asociaciones ni jugadores, y ninguno de ellos lo
                patrocina ni lo aprueba. Los nombres de clubes y jugadores se usan solo para identificarlos en el
                juego. Onceo no muestra escudos, camisetas, fotos de jugadores ni imágenes de los clubes.
            </p>
        ),
    },
    {
        id: "cuenta",
        title: "Tu cuenta y el uso por menores",
        content: (
            <>
                <p>
                    Para armar un equipo necesitás una cuenta. Se crea ingresando con Google, indicando tu edad y
                    aceptando estos términos y la <Link href="/legal/privacidad">política de privacidad</Link>.
                    Cada persona usa una sola cuenta y es responsable de lo que se haga con ella.
                </p>
                <p>
                    Las personas menores de edad pueden jugar. Onceo no verifica la edad, así que les pedimos que lo
                    hagan con conocimiento de su madre, padre o tutor, que puede pedir en cualquier momento que se
                    borre la cuenta.
                </p>
            </>
        ),
    },
    {
        id: "conducta",
        title: "Reglas de conducta y foto de perfil",
        content: (
            <>
                <p>Al usar Onceo te comprometés a:</p>
                <ul>
                    <li>usar un nombre que no ofenda, no discrimine y no se haga pasar por otra persona;</li>
                    <li>no intentar entrar a cuentas o equipos ajenos ni alterar el funcionamiento del juego;</li>
                    <li>no usar programas para automatizar el juego ni sobrecargar el servicio.</li>
                </ul>
                <p>
                    La foto de perfil es opcional y solo la ves vos. Subí únicamente una foto tuya o una imagen que
                    tengas derecho a usar. No subas fotos de otras personas sin su permiso, ni imágenes ofensivas,
                    violentas o sexuales.
                </p>
            </>
        ),
    },
    {
        id: "titulares",
        title: "Tu equipo y tus titulares",
        content: (
            <p>
                Cada usuario arma su plantel y elige sus titulares, y responde por esa elección. Onceo no informa
                lesiones, suspensiones ni convocatorias: antes de cada fecha, revisá quién juega. Los puntos se
                calculan con las <Link href="/rules">reglas</Link> publicadas, y solo suman los titulares.
            </p>
        ),
    },
    {
        id: "datos-futbol",
        title: "Datos del fútbol",
        content: (
            <p>
                Los partidos, planteles y estadísticas vienen de un proveedor externo de datos deportivos. Pueden
                tener errores, demoras o cambios posteriores, y con ellos pueden cambiar los puntos. Onceo los
                corrige cuando el proveedor los corrige, pero no garantiza que estén completos ni al día.
            </p>
        ),
    },
    {
        id: "cierre",
        title: "Cierre de la cuenta",
        content: (
            <>
                <p>
                    Podés borrar tu cuenta cuando quieras desde tu perfil. Se borran tus datos y tus equipos, y no
                    se pueden recuperar.
                </p>
                <p>
                    Onceo puede suspender o cerrar una cuenta que no cumpla las reglas de conducta, avisando antes al
                    email de la cuenta, salvo que el problema exija actuar de inmediato. También puede dejar de
                    ofrecer el juego: en ese caso lo avisa con anticipación y borra todos los datos.
                </p>
            </>
        ),
    },
    {
        id: "cambios",
        title: "Cambios en estos términos",
        content: (
            <p>
                Si estos términos o la política de privacidad cambian, se publica una versión nueva con su fecha y
                te pedimos que la aceptes al volver a entrar. Hasta que la aceptes podés seguir viendo las secciones
                públicas y tu perfil, pero no modificar tus equipos.
            </p>
        ),
    },
    {
        id: "ley",
        title: "Ley aplicable",
        content: (
            <p>
                Estos términos se rigen por las leyes de la República Argentina. Ante un desacuerdo, primero
                escribinos para buscar una solución.
            </p>
        ),
    },
];
