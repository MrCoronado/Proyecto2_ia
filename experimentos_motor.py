
# Experimentos del motor minimax: miden el algoritmo, no cambian las reglas del juego.
# Uso: python experimentos_motor.py modulo.Clase [partidas] [semilla]
# Experimento 1: valor exacto del estado inicial. Experimento 2: partidas simuladas
# minimax contra minimax, para comparar el promedio con ese valor exacto.
# NOTA: este módulo no tiene docstring, así que sys.exit(__doc__) sin argumentos sale sin
# mensaje. Si se le agregara una docstring, ese texto empezaría a imprimirse (cambio de comportamiento).

import importlib
import math
import sys
import time

from minimax import evaluar_acciones, politica_minimax
from simulacion import jugar, semilla


def cargar_juego(ruta):
    """Crea el juego a partir de un texto 'modulo.Clase'.

    Separa el nombre del módulo y el de la clase, importa el módulo y crea una instancia.
    Así el juego se elige desde la línea de comandos sin cambiar el código.
    importlib, importar, instancia.
    """
    modulo, clase = ruta.rsplit(".", 1)
    return getattr(importlib.import_module(modulo), clase)()


def experimento_1(juego):
    """Experimento 1: calcula el valor exacto del estado inicial y la mejor primera jugada de la persona.

    Imprime el valor de cada acción y devuelve la Decision. experimento_2 usa ese valor
    como referencia. valor exacto, estado inicial, referencia.
    """
    print("=" * 64)
    print("EXPERIMENTO 1: valor del estado inicial")
    print("=" * 64)
    d = evaluar_acciones(juego, juego.estado_inicial())
    print("Valor de cada primera acción de la persona (desde el punto de vista")
    print("del PNJ: +1 gana el PNJ, -1 gana la persona):\n")
    for accion, valor in d.valores.items():
        # la persona es MIN: su mejor acción es la de menor valor para el PNJ
        marca = "  <- la mejor para la persona" if accion == d.accion else ""
        print(f"  {accion:<16} {str(valor):>10}  ({float(valor):+.4f}){marca}")
    print(f"\nValor del estado inicial: {d.valor}  ({float(d.valor):+.4f})")
    if d.valor > 0:
        quien = "el PNJ tiene ventaja"
    elif d.valor < 0:
        quien = "la persona tiene ventaja"
    else:
        quien = "la partida está equilibrada"
    print(f"Conclusión: le conviene a la persona '{d.accion}' y {quien}.")
    print(f"Árbol completo: {d.nodos} nodos ({d.nodos_unicos} estados distintos), "
          f"{d.tiempo:.3f} s.")
    return d


def experimento_2(juego, valor_inicial, partidas=10000, valor_semilla=123):
    """Experimento 2: juega muchas partidas minimax contra minimax y compara con el valor exacto.

    Calcula el promedio de resultados (+1, 0, -1), la varianza, el error estándar y z: cuántos
    errores estándar separan el promedio del valor exacto. Devuelve (promedio, error, z).
    promedio, varianza, error estándar, z.
    """
    print("\n" + "=" * 64)
    print(f"EXPERIMENTO 2: minimax contra minimax, {partidas} partidas "
          f"(semilla {valor_semilla})")
    print("=" * 64)
    politica = politica_minimax()              # memoria compartida: solo acelera
    rng = semilla(valor_semilla)
    cuenta = {1: 0, 0: 0, -1: 0}
    inicio = time.perf_counter()
    for _ in range(partidas):
        cuenta[jugar(juego, politica, politica, rng)] += 1
    segundos = time.perf_counter() - inicio

    # varianza = E[X²] - promedio², donde E[X²] es la fracción de partidas que no fueron empate
    promedio = (cuenta[1] - cuenta[-1]) / partidas
    varianza = (cuenta[1] + cuenta[-1]) / partidas - promedio ** 2
    error = math.sqrt(varianza / partidas)     # error estándar del promedio
    v = float(valor_inicial)
    # si el error es 0 (todas las partidas dieron lo mismo), z queda en 0 para no dividir entre cero
    z = abs(promedio - v) / error if error else 0.0

    print(f"  Gana el PNJ (+1): {cuenta[1]:>6}  ({cuenta[1] / partidas:.2%})")
    print(f"  Empates     (0):  {cuenta[0]:>6}  ({cuenta[0] / partidas:.2%})")
    print(f"  Gana persona (-1): {cuenta[-1]:>5}  ({cuenta[-1] / partidas:.2%})")
    print(f"\n  Promedio de resultados: {promedio:+.4f}")
    print(f"  Valor del estado inicial: {v:+.4f}")
    print(f"  Diferencia: {abs(promedio - v):.4f}  (error estándar {error:.4f}, "
          f"{z:.2f} errores)")
    # NOTA: el umbral de 3 errores estándar es una elección del código; aquí no se justifica
    veredicto = "se acerca al valor del estado inicial" if z < 3 else "NO coincide"
    print(f"  Resultado: el promedio {veredicto}. ({segundos:.1f} s)")
    return promedio, error, z


if __name__ == "__main__":
    # punto de entrada: lee los argumentos de la línea de comandos y corre los dos experimentos
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    juego = cargar_juego(sys.argv[1])
    partidas = int(sys.argv[2]) if len(sys.argv) > 2 else 10000
    valor_semilla = int(sys.argv[3]) if len(sys.argv) > 3 else 123
    d = experimento_1(juego)
    experimento_2(juego, d.valor, partidas, valor_semilla)