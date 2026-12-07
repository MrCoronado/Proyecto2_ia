# Opción 1: La cripta del nigromante (parte de la Persona 2)

## Opciones elegidas

El equipo escogió la **opción 1, la cripta del nigromante** (esta parte) y la **opción 2, emboscada en el puente** (Persona 3).

En la cripta, el paladín (persona, 12 PV) y el nigromante (PNJ, 11 PV) se enfrentan durante 6 turnos alternados, empezando la persona. Gana quien deje al rival en 0 PV o, si se acaban los turnos, quien tenga más PV (con los mismos PV hay empate).

## Representación del estado

El estado es una tupla inmutable (`namedtuple` `Estado` en `cripta.py`) con 7 campos:

| Campo | Valores | Significado |
|---|---|---|
| `turno` | 0 a 6 | Turnos ya jugados. Si es par juega la persona, si es impar el PNJ. |
| `pv_paladin` | 0 a 12 | Puntos de vida del paladín. |
| `pv_nigromante` | 0 a 11 | Puntos de vida del nigromante. |
| `escudo_paladin` | True/False | El escudo del paladín está activo. |
| `escudo_nigromante` | True/False | El escudo del nigromante está activo. |
| `pocion` | True/False | El paladín aún tiene la poción. |
| `drenar` | True/False | El nigromante aún tiene Drenar vida. |

Estado inicial: `Estado(turno=0, pv_paladin=12, pv_nigromante=11, escudo_paladin=False, escudo_nigromante=False, pocion=True, drenar=True)`.

Se eligió una tupla inmutable porque dos estados iguales se comparan como iguales y se pueden usar como claves de diccionario. Así `resultados()` junta en una sola rama las caras del dado que dejan el mismo estado, sumando sus probabilidades.

## Acciones y nodos de azar

Las acciones se listan en el orden de la tabla del enunciado, que es el orden de desempate.

| Paladín | Nigromante | Dado | Ramas de azar (ya fusionadas) |
|---|---|---|---|
| Espada | Rayo | d4 | Hasta 4 ramas de 1/4 (daño 1, 2, 3 o 4). Con escudo rival, los daños 1, 2 y 3 quedan en 0 y se juntan en una rama de 3/4. |
| Golpe sagrado | Maldición | d6 | 2 ramas: acierta (4, 5 o 6) con 1/2 y hace 6 de daño; falla (1, 2 o 3) con 1/2. |
| Escudo | Escudo | — | 1 rama con probabilidad 1. Solo es legal si el escudo propio no está activo. |
| Poción (una vez) | — | d4 + 2 | Hasta 4 ramas de 1/4. Si la curación pasa de 12, las caras que dejan al paladín en 12 se juntan. |
| — | Drenar vida (una vez) | d4 | Hasta 4 ramas de 1/4: el paladín pierde el daño y el nigromante recupera lo mismo, sin pasar de 11. |

Probabilidades exactas con `fractions.Fraction`.

Decisiones de interpretación de las reglas:
- El escudo se gasta con el siguiente golpe que reciba, aunque el daño quede en 0. Si la Maldición o el Golpe sagrado fallan, no hay golpe y el escudo sigue activo.
- Drenar vida cura lo que realmente causó, es decir, el daño después de restar el escudo.
- Los PV nunca bajan de 0 ni superan su valor inicial.

## Comprobación

`test_cripta.py` reproduce el ejemplo 3.1 del enunciado (turno 6, paladín 10, nigromante 7): Rayo −1/4, Maldición 0, Escudo −1, Drenar vida +1/2, y el PNJ escoge Drenar vida. También prueba el escudo, los topes de PV, las acciones de un solo uso y el final por 0 PV.

Valor del estado inicial calculado con el motor: **27/1024 ≈ 0.026** (ligera ventaja del nigromante). Valor de cada primera acción del paladín: Espada 89/1024, Golpe sagrado 27/1024, Escudo 59/512, Poción 67/128. Le conviene empezar con Golpe sagrado.

## Instrucciones para ejecutar

Requiere Python 3.8 o más reciente, sin librerías externas.

```bash
python consola.py               # partida con semilla 0
python consola.py --semilla 7   # otra semilla; la misma semilla repite los mismos dados
python test_cripta.py           # pruebas de las reglas
```

En cada turno se muestran el estado, la acción y el dado. En el turno del PNJ también se muestran el valor de cada acción, la elegida, los nodos recorridos y el tiempo.
