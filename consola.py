"""
Interfaz de consola: una persona contra el PNJ, en cualquiera de los dos juegos.

Uso:
    python consola.py                              # la cripta, semilla 0
    python consola.py --juego puente               # el puente, semilla 0
    python consola.py --juego cripta --semilla 7   # misma semilla = mismos dados

Solo se encarga de mostrar y pedir datos: las reglas están en cripta.py y
puente.py, y la decisión del PNJ en minimax.py. La consola es genérica: usa
la interfaz común más dado(s, a), aplicar(s, a, tirada) y mostrar(s), que
ofrecen los dos juegos.
"""

import argparse
import random

from cripta import Cripta
from minimax import evaluar_acciones
from puente import Puente

# nombre en --juego -> (clase del juego, título, nombre de la persona, nombre del PNJ)
JUEGOS = {
    "cripta": (Cripta, "La cripta del nigromante", "paladín", "nigromante"),
    "puente": (Puente, "Emboscada en el puente", "exploradora", "capitán goblin"),
}


def pedir_accion(acciones):
    """Muestra las acciones legales numeradas y repite la pregunta hasta que el número sea válido.

    Devuelve el nombre de la acción elegida. input, validación, opciones numeradas.
    """
    for i, a in enumerate(acciones, 1):
        print(f"  {i}. {a}")
    while True:
        opcion = input("Tu acción (número): ").strip()
        if opcion.isdigit() and 1 <= int(opcion) <= len(acciones):
            return acciones[int(opcion) - 1]
        print("Opción no válida, intenta de nuevo.")


def jugar(nombre_juego, semilla):
    """Corre una partida completa en la consola.

    En cada turno muestra el estado; la persona escoge su acción y el PNJ la calcula con minimax.
    Tira el dado con su propio generador y aplica la tirada. Al final anuncia al ganador.
    Esta jugar() no es la de simulacion.py, que solo juega sin mostrar nada.
    partida, turno, dado, semilla.
    """
    clase, titulo, persona, pnj = JUEGOS[nombre_juego]
    juego = clase()
    dados = random.Random(semilla)  # generador propio: la semilla fija todas las tiradas
    s = juego.estado_inicial()
    print(f"=== {titulo} (semilla {semilla}) ===")

    while not juego.es_final(s):
        print("\n" + juego.mostrar(s))
        acciones = juego.acciones(s)  # solo se ofrecen acciones legales

        if juego.jugador(s) == "PERSONA":
            print(f"Tu turno ({persona}):")
            accion = pedir_accion(acciones)
            print(f"{persona.capitalize()} usa {accion}.")
        else:
            d = evaluar_acciones(juego, s)
            accion, valores, nodos, segundos = d.accion, d.valores, d.nodos, d.tiempo
            print(f"Turno del {pnj} (minimax):")
            for a in acciones:
                v = valores[a]
                print(f"  {a:<18} valor = {str(v):>8}  (≈ {float(v):+.4f})")
            print(f"  Elige: {accion} | nodos recorridos: {nodos} | tiempo: {segundos:.4f} s")

        # Se lanza el dado de verdad (no se elige una rama del árbol) y se aplica la tirada.
        caras = juego.dado(s, accion)
        tirada = dados.randint(1, caras) if caras else None
        print(f"  Dado d{caras}: sale {tirada}" if caras else "  (sin dado)")
        s = juego.aplicar(s, accion, tirada)

    print("\nFin de la partida:\n" + juego.mostrar(s))
    print({1: f"Gana el {pnj} (PNJ).", -1: f"¡Gana la persona ({persona}, tú)!",
           0: "Empate."}[juego.utilidad(s)])


if __name__ == "__main__":
    # lee --juego (cripta o puente) y --semilla (dados fijos) desde la línea de comandos
    parser = argparse.ArgumentParser(description="Partida de una persona contra el PNJ.")
    parser.add_argument("--juego", choices=JUEGOS, default="cripta", help="cripta o puente")
    parser.add_argument("--semilla", type=int, default=0, help="semilla de los dados")
    args = parser.parse_args()
    jugar(args.juego, args.semilla)
