"""
Jugadores simulados para el experimento 3 (no usan minimax).

Una política es una función politica(juego, estado) -> acción, igual que la
de politica_minimax() en minimax.py, así que todas sirven con simulacion.jugar()
y funcionan tanto para el PNJ como para la persona.

- Al azar: escoge cualquier acción legal, todas con la misma probabilidad.
- Voraz: solo mira el efecto inmediato de su acción. Para cada acción legal
  calcula el puntaje esperado del estado que queda justo después (con las
  probabilidades exactas del dado) y escoge la mejor. No mira qué hará el
  rival después ni los turnos siguientes.

El puntaje se mide desde el punto de vista del PNJ (igual que la utilidad):
el PNJ voraz busca el mayor y la persona voraz el menor. Si hay empate, se
queda con la primera acción según el orden de la tabla.
"""

from juego import PNJ
import puente


def puntaje_cripta(s):
    """Efecto inmediato en la cripta: diferencia de PV (nigromante - paladín).

    Sube cuando el nigromante hace daño o se cura y baja cuando el paladín
    hace daño o se cura. El Escudo no cambia los PV, así que vale 0."""
    return s.pv_nigromante - s.pv_paladin


def puntaje_puente(s):
    """Efecto inmediato en el puente, desde el punto de vista del goblin.

    Si la acción termina la partida, eso pesa más que todo lo demás (±100).
    Si no: daño que lleva la exploradora, menos daño que lleva el goblin,
    menos las columnas que ha avanzado la exploradora (1 PV vale lo mismo
    que 1 columna). Moverse de lado o bloquear no cambia el puntaje."""
    if s.exploradora[1] == puente.SALIDA or s.pv_goblin == 0:
        return -100                     # gana la exploradora
    if s.pv_exploradora == 0:
        return 100                      # gana el goblin
    danio_exploradora = puente.PV_EXPLORADORA - s.pv_exploradora
    danio_goblin = puente.PV_GOBLIN - s.pv_goblin
    avance = s.exploradora[1] - 1       # empieza en la columna 1
    return danio_exploradora - danio_goblin - avance


def politica_azar(rng):
    """Escoge una acción legal al azar.

    `rng` es un generador propio, distinto del de los dados, para que las
    decisiones al azar no cambien las tiradas de la partida."""
    def politica(juego, estado):
        return rng.choice(juego.acciones(estado))
    return politica


def efecto_esperado(juego, estado, accion, puntaje):
    """Nodo de azar de un solo nivel: suma de P(r) * puntaje(s') de la acción."""
    return sum(p * puntaje(nuevo) for p, nuevo in juego.resultados(estado, accion))


def politica_voraz(puntaje):
    """Jugador voraz: la acción con mejor efecto inmediato esperado."""
    def politica(juego, estado):
        maximiza = juego.jugador(estado) == PNJ
        elegida, mejor = None, None
        for accion in juego.acciones(estado):      # en el orden de la tabla
            valor = efecto_esperado(juego, estado, accion, puntaje)
            if elegida is None or (valor > mejor if maximiza else valor < mejor):
                elegida, mejor = accion, valor     # solo cambia si es estrictamente mejor
        return elegida
    return politica
