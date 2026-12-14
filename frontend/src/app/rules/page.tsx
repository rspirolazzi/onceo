export default function RulesPage() {
    return (
        <div className="reglas">
            <h1>Reglas del juego</h1>
            <section>
                <h2>1. Armá tu equipo</h2>
                <p>
                    Elegí jugadores de la liga argentina: hasta 3 arqueros, 4 defensores, 4 mediocampistas y 4 delanteros.
                    Después definí los 11 titulares.
                </p>
            </section>
            <section>
                <h2>2. Calendario</h2>
                <p>
                    Una <strong>fecha</strong> es una ronda de partidos de la liga: empieza con su primer partido y termina con el
                    último.
                </p>
                <p>
                    <strong>El plantel queda fijo mientras se juega la liga</strong>: desde unos días antes de que empiece hasta que
                    termina, no podés agregar ni quitar jugadores. Se vuelve a abrir en los recesos de la liga, si los hay. Si
                    todavía no tenés equipo y la liga ya empezó, podés crear el primero entre fechas y elegir su plantel: suma
                    desde la fecha siguiente y después su plantel también queda fijo.
                </p>
                <p>
                    <strong>Los titulares se cambian hasta unas horas antes de cada fecha</strong>. Desde ese momento y mientras se
                    juega, están cerrados; se abren cuando termina. La pantalla de tu equipo dice hasta cuándo podés cambiar cada
                    cosa, en hora argentina.
                </p>
                <p>
                    <strong>Cada fecha suma solo a quienes eran titulares cuando se cerraron los titulares</strong>, y el total del
                    equipo es la suma de lo que hizo en cada partido. Un partido postergado suma en su fecha con esos mismos
                    titulares; uno adelantado, con los del momento en que empezó.
                </p>
            </section>
            <section>
                <h2>3. Puntuación</h2>
                <p>
                    Tus jugadores suman o restan según lo que hicieron en cada partido real. En cada fecha, tu equipo suma solo a los titulares que tenía cuando se cerraron los cambios de titulares.
                </p>
                <table className="table mt-4">
                    <thead>
                        <tr>
                            <th>Acción</th>
                            <th>Puntos</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>Calificación Onceo</td>
                            <td>0 a 10 puntos</td>
                        </tr>
                        <tr>
                            <td>Figura de la cancha</td>
                            <td>+4</td>
                        </tr>
                        <tr>
                            <td>Gol convertido por delantero</td>
                            <td>+4</td>
                        </tr>
                        <tr>
                            <td>Gol convertido por volante</td>
                            <td>+6</td>
                        </tr>
                        <tr>
                            <td>Gol convertido por defensor</td>
                            <td>+9</td>
                        </tr>
                        <tr>
                            <td>Gol convertido por arquero</td>
                            <td>+12</td>
                        </tr>
                        <tr>
                            <td>Gol de penal</td>
                            <td>+3 adicionales</td>
                        </tr>
                        <tr>
                            <td>Gol de visitante</td>
                            <td>+2 adicionales</td>
                        </tr>
                        <tr>
                            <td>Valla invicta (arquero)</td>
                            <td>+3</td>
                        </tr>
                        <tr>
                            <td>Valla invicta (defensor)</td>
                            <td>+2</td>
                        </tr>
                        <tr>
                            <td>Penal atajado</td>
                            <td>+4</td>
                        </tr>
                        <tr>
                            <td>Goles recibidos (arquero)</td>
                            <td>-1 por gol</td>
                        </tr>
                        <tr>
                            <td>Tarjeta amarilla</td>
                            <td>-2</td>
                        </tr>
                        <tr>
                            <td>Tarjeta roja</td>
                            <td>-4</td>
                        </tr>
                        <tr>
                            <td>Penal errado</td>
                            <td>-4</td>
                        </tr>
                    </tbody>
                </table>
                <p className="mt-4">
                    <strong>Figura de la cancha:</strong> es el jugador con la mejor calificación del partido. Si hay empate, suman todos los que la comparten.
                </p>
                <p>
                    <strong>Valla invicta:</strong> suman los arqueros y defensores que jugaron, si su equipo no recibió goles en todo el partido.
                </p>
                <p>
                    <strong>Capitán:</strong> quien fue capitán de su equipo en el partido real duplica únicamente su Calificación Onceo. Las demás acciones se suman o restan normalmente.
                </p>
                <p>
                    <strong>Penalidades adicionales:</strong> Si un jugador que no es arquero ocupa el arco, no se le asignan puntos por goles recibidos ni por atajar penales.
                </p>
            </section>
            <section>
                <h2>4. Vos elegís a tus titulares</h2>
                <p>
                    Onceo no informa lesiones, suspensiones ni convocatorias. Antes de cada fecha, revisá quién juega:
                    los titulares que elegís son tu responsabilidad, y solo ellos suman.
                </p>
            </section>
            <section>
                <h2>5. Próximamente</h2>
                <p>Estas funciones todavía no están disponibles:</p>
                <ul>
                    <li><strong>Ligas:</strong> públicas o privadas, para competir con amigos.</li>
                    <li><strong>Suplentes automáticos:</strong> si un titular no juega, entra el suplente de su puesto.</li>
                    <li><strong>Transferencias:</strong> una cantidad limitada por semana.</li>
                    <li><strong>Goles en contra:</strong> van a restar 2 puntos.</li>
                    <li><strong>Presupuesto:</strong> un límite para armar el plantel.</li>
                </ul>
            </section>
        </div>
    );
}
