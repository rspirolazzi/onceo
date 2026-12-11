import Link from "next/link";
import { Contact, type LegalSection } from "./LegalDocument";
import type { LegalOwner } from "./owner";

export const privacySections = (owner: LegalOwner): LegalSection[] => [
    {
        id: "responsable",
        title: "Quién es responsable de tus datos",
        content: <Contact owner={owner} />,
    },
    {
        id: "que-datos",
        title: "Qué datos guardamos",
        content: (
            <>
                <p>Solo estos:</p>
                <ul>
                    <li>tu nombre, que podés cambiar;</li>
                    <li>tu edad, como la indicás;</li>
                    <li>tu email y el identificador de tu cuenta de Google, para reconocerte al ingresar;</li>
                    <li>tu foto de perfil, solo si la subís;</li>
                    <li>qué versión de estos textos aceptaste y cuándo;</li>
                    <li>los equipos que armás.</li>
                </ul>
                <p>
                    No guardamos contraseñas ni la foto de tu cuenta de Google. Cuando subís una foto, la guardamos
                    reducida y sin sus datos ocultos, como el lugar donde se sacó.
                </p>
            </>
        ),
    },
    {
        id: "para-que",
        title: "Para qué los usamos",
        content: (
            <p>
                Para crear tu cuenta, reconocerte al ingresar, mostrarte tu perfil y guardar tus equipos y sus
                puntos. La edad nos permite saber si quien juega es menor. No usamos tus datos para nada más.
            </p>
        ),
    },
    {
        id: "donde",
        title: "Dónde se guardan y quién los ve",
        content: (
            <p>
                En la base de datos de Onceo, en el servidor donde funciona el juego. Tus datos personales y tu foto
                los ves solo vos. Los registros técnicos del sistema no guardan nombres, emails, edades ni fotos.
            </p>
        ),
    },
    {
        id: "no-se-venden",
        title: "No se venden ni se usan para publicidad",
        content: (
            <p>
                No vendemos, alquilamos ni cedemos tus datos, y no los usamos para publicidad ni para armar perfiles.
                Solo los entregaríamos si una autoridad competente lo exige conforme a la ley.
            </p>
        ),
    },
    {
        id: "servicios-externos",
        title: "Servicios externos",
        content: (
            <ul>
                <li>
                    <strong>Google</strong>: lo usás para ingresar. Al hacerlo, Google le informa a Onceo tu nombre,
                    tu email y el identificador de tu cuenta. Lo que Google hace con tus datos se rige por su propia
                    política de privacidad.
                </li>
                <li>
                    <strong>API-Football</strong>: provee los datos de partidos, planteles y estadísticas. No recibe
                    ningún dato tuyo.
                </li>
            </ul>
        ),
    },
    {
        id: "conservacion",
        title: "Cuánto tiempo los conservamos",
        content: (
            <p>
                Mientras tengas tu cuenta. Si la borrás, se borran en el momento tus datos, tu foto y tus equipos.
                Hoy no hay copias de respaldo automáticas. Si se agregan, se conservarán 30 días como máximo, y al
                restaurar una no se recuperarán las cuentas ya borradas.
            </p>
        ),
    },
    {
        id: "tus-derechos",
        title: "Cómo verlos, corregirlos y borrarlos",
        content: (
            <>
                <p>
                    En tu <Link href="/profile">perfil</Link> podés ver todos tus datos, cambiar tu nombre y tu edad,
                    subir, cambiar o quitar tu foto, y borrar tu cuenta. También podés pedirlo escribiendo al
                    contacto de arriba.
                </p>
                <p>
                    El titular de los datos personales tiene la facultad de ejercer el derecho de acceso a los mismos
                    en forma gratuita a intervalos no inferiores a seis meses, salvo que se acredite un interés
                    legítimo al efecto conforme lo establecido en el artículo 14, inciso 3 de la Ley N° 25.326.
                </p>
            </>
        ),
    },
    {
        id: "reclamos",
        title: "Reclamos y autoridad de control",
        content: (
            <>
                <p>Si tenés un reclamo sobre tus datos, escribí primero al contacto de arriba.</p>
                <p>
                    La Agencia de Acceso a la Información Pública, en su carácter de Órgano de Control de la Ley
                    N° 25.326, tiene la atribución de atender las denuncias y reclamos que interpongan quienes
                    resulten afectados en sus derechos por incumplimiento de las normas vigentes en materia de
                    protección de datos personales. Más información en{" "}
                    <a href="https://www.argentina.gob.ar/aaip" rel="noopener noreferrer">argentina.gob.ar/aaip</a>.
                </p>
            </>
        ),
    },
    {
        id: "menores",
        title: "Datos de menores de edad",
        content: (
            <p>
                Las personas menores de edad pueden registrarse. Guardamos los mismos datos que para cualquier
                usuario, nada de su cuenta es público y no verificamos la edad. Su madre, padre o tutor puede pedir
                ver o borrar sus datos escribiendo al contacto de arriba.
            </p>
        ),
    },
    {
        id: "cookies",
        title: "Cookies",
        content: (
            <>
                <p>
                    Usamos solo las cookies necesarias para que funcione el ingreso: la que mantiene tu sesión
                    abierta, una de seguridad que evita pedidos falsificados y una que recuerda a qué página volver
                    después de ingresar. No usamos cookies de análisis ni de publicidad.
                </p>
                <p>
                    Las páginas de Onceo no cargan contenido de otros sitios. Solo al ingresar pasás por la página de
                    Google.
                </p>
            </>
        ),
    },
    {
        id: "cambios",
        title: "Cambios en esta política",
        content: (
            <p>
                Si esta política cambia, se publica una versión nueva con su fecha y te pedimos que la aceptes al
                volver a entrar. También podés leer los <Link href="/legal/terminos">términos y condiciones</Link>.
            </p>
        ),
    },
];
