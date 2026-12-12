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
    """Mide el efecto inmediato en la cripta: PV del nigromante menos PV del paladín.

    Sube cuando el nigromante daña o se cura, y baja cuando lo hace el paladín. El Escudo
    no cambia los PV, así que vale 0. puntaje, diferencia de PV, efecto inmediato.
    """
    return s.pv_nigromante - s.pv_paladin


def puntaje_puente(s):
    """Mide el efecto inmediato en el puente, desde el goblin (PNJ).

    Si la partida termina, pesa más que todo: -100 si gana la exploradora, +100 si gana el goblin.
    Si no: daño que lleva la exploradora, menos daño que recibe el goblin y menos columnas
    avanzadas (1 PV vale lo mismo que 1 columna). puntaje, daño, avance, ±100.
    """
    if s.exploradora[1] == puente.SALIDA or s.pv_goblin == 0:
        return -100                     # gana la exploradora
    if s.pv_exploradora == 0:
        return 100                      # gana el goblin
    danio_exploradora = puente.PV_EXPLORADORA - s.pv_exploradora
    danio_goblin = puente.PV_GOBLIN - s.pv_goblin
    avance = s.exploradora[1] - 1       # empieza en la columna 1
    return danio_exploradora - danio_goblin - avance


def politica_azar(rng):
    """Crea un jugador que escoge una acción legal al azar, con la misma probabilidad para todas.

    rng es un generador propio, distinto del de los dados, para que sus decisiones no cambien
    las tiradas de la partida. al azar, generador separado, política.
    """
    def politica(juego, estado):
        """Escoge una acción legal con rng.choice."""
        return rng.choice(juego.acciones(estado))
    return politica


def efecto_esperado(juego, estado, accion, puntaje):
    """Calcula el puntaje esperado de una acción: suma de P(r) * puntaje(estado nuevo).

    Recorre las ramas del dado de un solo nivel, sin mirar turnos siguientes.
    valor esperado, nodo de azar, un solo nivel.
    """
    return sum(p * puntaje(nuevo) for p, nuevo in juego.resultados(estado, accion))


def politica_voraz(puntaje):
    """Crea un jugador voraz: escoge la acción con mejor efecto inmediato esperado.

    Solo cambia de elección si una acción es estrictamente mejor, así que en empate gana la
    primera de la tabla. voraz, efecto inmediato, desempate.
    """
    def politica(juego, estado):
        """Elige la acción de mayor puntaje (PNJ) o de menor puntaje (persona)."""
        maximiza = juego.jugador(estado) == PNJ
        elegida, mejor = None, None
        for accion in juego.acciones(estado):      # en el orden de la tabla
            valor = efecto_esperado(juego, estado, accion, puntaje)
            if elegida is None or (valor > mejor if maximiza else valor < mejor):
                elegida, mejor = accion, valor     # solo cambia si es estrictamente mejor
        return elegida
    return politica
