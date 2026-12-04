
import importlib
import math
import sys
import time

from minimax import evaluar_acciones, politica_minimax
from simulacion import jugar, semilla


def cargar_juego(ruta):
    modulo, clase = ruta.rsplit(".", 1)
    return getattr(importlib.import_module(modulo), clase)()


def experimento_1(juego):
    print("=" * 64)
    print("EXPERIMENTO 1: valor del estado inicial")
    print("=" * 64)
    d = evaluar_acciones(juego, juego.estado_inicial())
    print("Valor de cada primera acción de la persona (desde el punto de vista")
    print("del PNJ: +1 gana el PNJ, -1 gana la persona):\n")
    for accion, valor in d.valores.items():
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

    promedio = (cuenta[1] - cuenta[-1]) / partidas
    varianza = (cuenta[1] + cuenta[-1]) / partidas - promedio ** 2
    error = math.sqrt(varianza / partidas)     # error estándar del promedio
    v = float(valor_inicial)
    z = abs(promedio - v) / error if error else 0.0

    print(f"  Gana el PNJ (+1): {cuenta[1]:>6}  ({cuenta[1] / partidas:.2%})")
    print(f"  Empates     (0):  {cuenta[0]:>6}  ({cuenta[0] / partidas:.2%})")
    print(f"  Gana persona (-1): {cuenta[-1]:>5}  ({cuenta[-1] / partidas:.2%})")
    print(f"\n  Promedio de resultados: {promedio:+.4f}")
    print(f"  Valor del estado inicial: {v:+.4f}")
    print(f"  Diferencia: {abs(promedio - v):.4f}  (error estándar {error:.4f}, "
          f"{z:.2f} errores)")
    veredicto = "se acerca al valor del estado inicial" if z < 3 else "NO coincide"
    print(f"  Resultado: el promedio {veredicto}. ({segundos:.1f} s)")
    return promedio, error, z


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    juego = cargar_juego(sys.argv[1])
    partidas = int(sys.argv[2]) if len(sys.argv) > 2 else 10000
    valor_semilla = int(sys.argv[3]) if len(sys.argv) > 3 else 123
    d = experimento_1(juego)
    experimento_2(juego, d.valor, partidas, valor_semilla)