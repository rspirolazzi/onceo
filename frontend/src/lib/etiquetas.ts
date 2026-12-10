// Traducción de los valores que llegan en inglés desde la API de fútbol

const PUESTOS: Record<string, string> = {
    Goalkeeper: "Arquero", Defender: "Defensor", Midfielder: "Mediocampista", Attacker: "Delantero",
    G: "ARQ", D: "DEF", M: "MED", F: "DEL",
};

export const puesto = (valor?: string | null) => (valor ? PUESTOS[valor] ?? valor : "");

const ESTADOS: Record<string, string> = {
    TBD: "Fecha y hora a confirmar",
    NS: "Por jugarse",
    "1H": "Primer tiempo",
    HT: "Entretiempo",
    "2H": "Segundo tiempo",
    ET: "Tiempo suplementario",
    BT: "Descanso del suplementario",
    P: "Penales en juego",
    SUSP: "Suspendido",
    INT: "Interrumpido",
    FT: "Finalizado",
    AET: "Finalizado en tiempo suplementario",
    PEN: "Finalizado por penales",
    PST: "Postergado",
    CANC: "Cancelado",
    ABD: "Abandonado",
    AWD: "Definido por escritorio",
    WO: "Ganado por no presentación",
    LIVE: "En juego",
};

export const estadoPartido = (codigo: string) => ESTADOS[codigo] ?? codigo;

const ESTADISTICAS: Record<string, string> = {
    appearences: "Partidos", lineups: "Titular", minutes: "Minutos", number: "Número", position: "Puesto",
    rating: "Calificación", captain: "Capitán", in: "Entró", out: "Salió", bench: "Banco", total: "Total",
    on: "Al arco", conceded: "Recibidos", assists: "Asistencias", saves: "Atajadas", key: "Clave",
    accuracy: "Precisión", blocks: "Bloqueos", interceptions: "Intercepciones", won: "Ganados",
    attempts: "Intentos", success: "Logrados", past: "Superado", drawn: "Recibidas", committed: "Cometidas",
    yellow: "Amarillas", yellowred: "Doble amarilla", red: "Rojas", commited: "Cometidos",
    scored: "Convertidos", missed: "Errados", saved: "Atajados",
};

export const estadistica = (clave: string) => ESTADISTICAS[clave] ?? clave;
