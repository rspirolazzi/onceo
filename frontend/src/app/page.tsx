"use client";

import Link from "next/link";
import { useSession } from "next-auth/react";
import styles from "./home.module.scss";

// Formación 4-3-3 sobre una cancha de 100 x 130, atacando hacia arriba
const FORMACION = [
  [50, 118],
  [14, 94], [38, 98], [62, 98], [86, 94],
  [22, 63], [50, 68], [78, 63],
  [20, 30], [50, 20], [80, 30],
];

const PASOS = [
  { titulo: "Armá tu plantel", texto: "Elegí jugadores de los 28 equipos: hasta 3 arqueros, 4 defensores, 4 mediocampistas y 4 delanteros." },
  { titulo: "Elegí tus 11", texto: "Definí los titulares y miralos ubicados en la cancha." },
  { titulo: "Sumá puntos", texto: "Goles, vallas invictas, tarjetas y calificación de cada partido se convierten en puntos." },
];

const GOLES = [
  { puntos: "+4", puesto: "Delantero" },
  { puntos: "+6", puesto: "Mediocampista" },
  { puntos: "+9", puesto: "Defensor" },
  { puntos: "+12", puesto: "Arquero" },
];

export default function Home() {
  const { data: session } = useSession();

  return (
    <main>
        <section className={`${styles.banda} ${styles.hero}`}>
          <img className={styles.ronda} src="/brand/onceo-isotipo-sobre-terracota.svg" alt="" />
          <div className="container">
            <div className={styles.heroTexto}>
              <h1 className={styles.titular}>Armá<br />tu once.</h1>
              <p className={styles.bajada}>
                Elegí jugadores reales de la liga argentina y sumá puntos con lo que hicieron en cada partido.
              </p>
              <div className={styles.acciones}>
                <Link href={session ? "/my-team" : "/auth/login"} className={styles.boton}>
                  {session ? "Ver mis equipos" : "Crear mi equipo"}
                </Link>
                <Link href="/fixtures/2023" className={styles.enlace}>Ver el fixture</Link>
              </div>
            </div>
          </div>
        </section>

        <section className={`${styles.banda} ${styles.juego}`}>
          <div className={`container ${styles.dosColumnas}`}>
            <div>
              <h2 className={styles.subtitulo}>Cómo se juega</h2>
              <ol className={styles.pasos}>
                {PASOS.map((paso) => (
                  <li key={paso.titulo}>
                    <h3>{paso.titulo}</h3>
                    <p>{paso.texto}</p>
                  </li>
                ))}
              </ol>
            </div>
            <svg className={styles.cancha} viewBox="0 0 100 130" role="img" aria-label="Once jugadores ubicados en la cancha, en formación 4-3-3">
              <g fill="none" stroke="#5E554D" strokeWidth=".6">
                <rect x="2" y="2" width="96" height="126" />
                <path d="M2 65H98M26 128V108H74V128M26 2V22H74V2" />
                <circle cx="50" cy="65" r="13" />
              </g>
              {FORMACION.map(([x, y], i) => (
                <circle key={i} cx={x} cy={y} r="5" fill={i === 9 ? "#F0531C" : "#FFFFFF"} />
              ))}
            </svg>
          </div>
        </section>

        <section className={`${styles.banda} ${styles.goles}`}>
          <div className="container">
            <h2 className={styles.subtitulo}>No todos los goles valen igual</h2>
            <dl className={styles.puntos}>
              {GOLES.map((gol) => (
                <div key={gol.puesto}>
                  <dt>{gol.puesto}</dt>
                  <dd>{gol.puntos}</dd>
                </div>
              ))}
            </dl>
            <p className={styles.nota}>
              De penal suma 3 más y de visitante, 2 más. <Link href="/rules">Ver todas las reglas</Link>
            </p>
          </div>
        </section>

        <section className={`${styles.banda} ${styles.origen}`}>
          <div className="container">
            <h2 className={styles.subtitulo}>Once, y un poco de Grecia</h2>
            <p>
              Onceo viene de los once que salen a la cancha. También fue un lugar de la antigua Arcadia,
              ligado al mito de Arión, el caballo inmortal. Por eso nuestra O es una ronda de once bloques:
              un equipo, un estadio y un teatro griego.
            </p>
          </div>
        </section>
    </main>
  );
}
