
## 1. Algoritmo: minimax con decisiones aleatorias

El PNJ elige su acción recorriendo el árbol de juego completo, desde el estado actual hasta el final de la partida (máximo 6 turnos), sin cortar por profundidad y sin función de evaluación. Es minimax con un tercer tipo de nodo, el de azar.

| Nodo | Quién decide | Valor del nodo |
| --- | --- | --- |
| MAX | El PNJ | El mayor valor entre sus hijos |
| MIN | La persona (se asume que juega lo mejor posible) | El menor valor entre sus hijos |
| AZAR | El dado | La suma de P(r) · V(hijo) sobre cada resultado r del dado |
| Final | Nadie | Utilidad: +1 si gana el PNJ, −1 si gana la persona, 0 si empatan |

El valor siempre se mide desde el punto de vista del PNJ. Un valor positivo en el estado inicial significa que el PNJ tiene ventaja; uno negativo, que la tiene la persona.

$$
V(s) = \begin{cases} U(s) & \text{si } s \text{ es final} \\ \max_a \sum_r P(r)\,V(s') & \text{si juega el PNJ} \\ \min_a \sum_r P(r)\,V(s') & \text{si juega la persona} \end{cases}
$$

Aquí `a` es la acción, `r` el resultado del dado y `s'` el estado que queda después de `a` y `r`.

```
valor(s):
    si es_final(s): devolver utilidad(s)                 # +1, 0 o -1
    para cada acción a legal en s:
        v[a] = suma de p * valor(s') sobre (p, s') en resultados(s, a)   # nodo de azar
    si juega el PNJ:      devolver max(v)                # nodo MAX
    si juega la persona:  devolver min(v)                # nodo MIN

decidir(s): la acción con mejor v[a]; en empate, la primera de la tabla
```

### Decisiones de diseño

- **Probabilidades exactas.** Se usan fracciones (`Fraction` de Python), nunca decimales ni dados lanzados para estimar. Los dados solo se lanzan al simular una partida, con semilla configurable.
- **Ramas agrupadas.** Los resultados del dado que dejan el mismo estado forman una sola rama con la suma de sus probabilidades (por ejemplo, «sale 4, 5 o 6» es una rama de probabilidad 1/2).
- **Desempate.** Si dos acciones tienen el mismo valor, se elige la primera según el orden de las tablas del enunciado.
- **Memoria de estados.** El número de turno forma parte del estado, así que un mismo estado siempre tiene el mismo futuro y su valor se calcula una sola vez. El enunciado pide buscar hasta el final, sin cortar por profundidad y sin función de evaluación: la memoria no hace ninguna de las dos cosas ni cambia el resultado. El contador de nodos sigue contando el árbol completo, como si no hubiera memoria.
- **Separación del código.** El motor (`minimax.py`) no conoce ninguna regla de juego: solo usa las seis funciones del contrato `juego.py` (estado inicial, jugador, acciones, resultados, es final y utilidad).
- **Qué se muestra en cada turno del PNJ.** El valor de cada acción posible, la elegida, los nodos recorridos (árbol completo y estados distintos) y el tiempo.

## 2. Nodos de azar y sus probabilidades

Cada acción con dado genera un nodo de azar cuyas ramas y probabilidades salen de las tablas del enunciado, y son exactas. Las acciones sin dado generan un nodo de azar de una sola rama, con probabilidad 1. Si varias ramas dejan el mismo estado (por ejemplo, cuando un escudo reduce el daño a 0), se juntan en una sola sumando sus probabilidades.

### Opción 1: La cripta del nigromante

| Acción | Quien la usa | Dado | Ramas y probabilidad |
| --- | --- | --- | --- |
| Espada | Paladín | d4 | Daño 1, 2, 3 o 4: 1/4 cada una. Si el rival tiene escudo: daño 0 con 3/4 y daño 1 con 1/4 |
| Golpe sagrado | Paladín | d6, 4 o más | 6 de daño: 1/2. No pasa nada: 1/2. Si el rival tiene escudo: 3 de daño |
| Escudo | Ambos | Sin dado | Una rama: 1 |
| Poción (una vez) | Paladín | d4 + 2 | Recupera 3, 4, 5 o 6 PV: 1/4 cada una, sin pasar de 12 PV |
| Rayo | Nigromante | d4 | Igual que la Espada |
| Maldición | Nigromante | d6, 4 o más | Igual que el Golpe sagrado |
| Drenar vida (una vez) | Nigromante | d4 | Daño 1, 2, 3 o 4: 1/4 cada una; recupera tantos PV como daño causó, sin pasar de 11 PV |

### Opción 2: Emboscada en el puente

| Acción | Quien la usa | Dado | Ramas y probabilidad |
| --- | --- | --- | --- |
| Moverse | Ambos | Sin dado | Una rama: 1 |
| Correr | Exploradora | d6, 3 o más | Avanza 2: 4/6 = 2/3 (sale 3, 4, 5 o 6). Avanza 1: 2/6 = 1/3 (sale 1 o 2) |
| Atacar de cerca | Ambos | d4 | Daño 1, 2, 3 o 4: 1/4 cada una |
| Disparar | Ambos | d6, 4 o más | 2 de daño: 1/2. Falla: 1/2 |
| Esperar | Ambos | Sin dado | Una rama: 1 |

En Correr el éxito es con 3 o más (probabilidad 4/6), a diferencia de Disparar y de las acciones de la opción 1, que son con 4 o más (probabilidad 3/6).

## 3. Árbol de los dos últimos turnos de una partida real

El árbol cubre el turno 5 (juega la persona, nodo MIN) y el turno 6 (juega el PNJ, nodo MAX), calculado a mano sobre una partida real y comprobado con la herramienta `arbol_texto.py`.

1. Se juega una partida con el juego real y se anota el estado al empezar el turno 5.
2. Se dibuja el nodo MIN del turno 5 con un nodo de azar por cada acción legal. Debajo de cada rama del dado se dibuja el nodo MAX del turno 6, con sus nodos de azar y los estados finales.
3. Se calcula de abajo hacia arriba: la utilidad de cada final (+1, 0 o −1), en cada nodo de azar la suma de probabilidad por valor, en cada nodo MAX el mayor valor y en cada nodo MIN el menor.
4. Se compara cada valor con la salida de la herramienta.

**Pendiente:** insertar aquí el estado del turno 5 de la partida real, el árbol dibujado con sus probabilidades y valores, y la acción que elige cada jugador.

## 4. Opción 1: la cripta del nigromante (opciones, estado y ejecución)

### Opciones elegidas

El equipo escogió la **opción 1, la cripta del nigromante**, y la **opción 2, emboscada en el puente**.

En la cripta, el paladín (persona, 12 PV) y el nigromante (PNJ, 11 PV) se enfrentan durante 6 turnos alternados, empezando la persona. Gana quien deje al rival en 0 PV o, si se acaban los turnos, quien tenga más PV (con los mismos PV hay empate).

### Representación del estado

El estado es una tupla inmutable (`namedtuple` `Estado` en `cripta.py`) con 7 campos:

| Campo | Valores | Significado |
| --- | --- | --- |
| `turno` | 0 a 6 | Turnos ya jugados. Si es par juega la persona, si es impar el PNJ |
| `pv_paladin` | 0 a 12 | Puntos de vida del paladín |
| `pv_nigromante` | 0 a 11 | Puntos de vida del nigromante |
| `escudo_paladin` | True/False | El escudo del paladín está activo |
| `escudo_nigromante` | True/False | El escudo del nigromante está activo |
| `pocion` | True/False | El paladín aún tiene la poción |
| `drenar` | True/False | El nigromante aún tiene Drenar vida |

Estado inicial: `Estado(turno=0, pv_paladin=12, pv_nigromante=11, escudo_paladin=False, escudo_nigromante=False, pocion=True, drenar=True)`.

Se eligió una tupla inmutable porque dos estados iguales se comparan como iguales y se pueden usar como claves de diccionario. Así `resultados()` junta en una sola rama las caras del dado que dejan el mismo estado, y el motor puede recordar el valor de cada estado.

Las acciones se listan en el orden de la tabla del enunciado (Espada, Golpe sagrado, Escudo, Poción para el paladín; Rayo, Maldición, Escudo, Drenar vida para el nigromante), que es el orden de desempate. Escudo solo es legal si el escudo propio no está activo; Poción y Drenar vida, solo si no se han usado. Las ramas de azar de cada acción están en la sección 2.

### Decisiones de interpretación de las reglas

- El escudo se gasta con el siguiente golpe que reciba, aunque el daño quede en 0. Si la Maldición o el Golpe sagrado fallan, no hay golpe y el escudo sigue activo.
- Drenar vida cura lo que realmente causó, es decir, el daño después de restar el escudo.
- Los PV nunca bajan de 0 ni superan su valor inicial.

### Comprobación

`test_cripta.py` reproduce el ejemplo 3.1 del enunciado (turno 6, paladín 10, nigromante 7): Rayo −1/4, Maldición 0, Escudo −1, Drenar vida +1/2, y el PNJ escoge Drenar vida. También prueba el escudo, los topes de PV, las acciones de un solo uso y el final por 0 PV.

Valor del estado inicial calculado con el motor: **27/1024 ≈ +0.026** (ligera ventaja del nigromante). Valor de cada primera acción del paladín: Espada 89/1024, Golpe sagrado 27/1024, Escudo 59/512, Poción 67/128. Al paladín le conviene empezar con Golpe sagrado.

### Instrucciones para ejecutar

Requiere Python 3.8 o más reciente, sin librerías externas.

```bash
python consola.py                              # la cripta, contra el nigromante, semilla 0
python consola.py --juego puente               # el puente, contra el capitán goblin, semilla 0
python consola.py --juego cripta --semilla 7   # otra semilla; la misma repite los mismos dados
python test_cripta.py           # pruebas de las reglas de la cripta
```

En cada turno se muestran el estado, la acción y el dado. En el turno del PNJ también se muestran el valor de cada acción, la elegida, los nodos recorridos y el tiempo.

## 5. Opción 2: emboscada en el puente (estado y ejecución)

En el puente (3 filas y 5 columnas), la exploradora (persona, 7 PV) empieza en la fila 2, columna 1, y quiere llegar a la columna 5. El capitán goblin (PNJ, 4 PV) empieza en la fila 2, columna 4, y quiere impedirlo. Son 6 turnos alternados y empieza la persona. La exploradora gana si llega a la columna 5 o si deja al goblin en 0 PV. El goblin gana si deja a la exploradora en 0 PV o si pasan los 6 turnos sin que ella cruce. No hay empates.

### Representación del estado

El estado es una tupla inmutable (`namedtuple` `Estado` en `puente.py`) con 5 campos:

| Campo | Valores | Significado |
| --- | --- | --- |
| `turno` | 0 a 6 | Turnos ya jugados. Si es par juega la persona, si es impar el PNJ |
| `exploradora` | (fila, columna) | Posición de la exploradora |
| `goblin` | (fila, columna) | Posición del capitán goblin |
| `pv_exploradora` | 0 a 7 | Puntos de vida de la exploradora |
| `pv_goblin` | 0 a 4 | Puntos de vida del goblin |

Estado inicial: `Estado(turno=0, exploradora=(2, 1), goblin=(2, 4), pv_exploradora=7, pv_goblin=4)`.

Igual que en la cripta, la tupla inmutable permite comparar estados y usarlos como claves de diccionario: `resultados()` junta las caras del dado que dejan el mismo estado (con la función `agrupar` de `juego.py`) y el motor puede recordar el valor de cada estado.

Las acciones se listan en este orden, que es el de desempate: Moverse arriba, Moverse abajo, Moverse izquierda, Moverse derecha, Correr (solo la exploradora), Atacar de cerca, Disparar y Esperar. Moverse se divide en cuatro acciones, una por dirección, en el orden en que las nombra el enunciado.

### Decisiones de interpretación de las reglas

- La fila 1 es la de arriba. Moverse solo es legal si la casilla existe y no la ocupa el rival. El goblin nunca puede entrar a la columna 5.
- Correr exige que las 2 casillas a la derecha existan y estén libres. Por eso desde la columna 4 no se puede correr (no hay columna 6), pero sí moverse a la 5 y ganar. Si el dado falla avanza 1, y esa casilla siempre está libre porque se revisó antes.
- Disparar solo necesita que el rival esté a distancia 2 o 3. El enunciado no habla de línea de vista, así que no se revisa.
- Los PV nunca bajan de 0.

### Comprobación

`test_puente.py` prueba las acciones legales del estado inicial, las dos ramas de Correr (2/3 y 1/3), el bloqueo de Correr, la prohibición de la columna 5 para el goblin, el daño de Atacar de cerca y de Disparar, los tres finales posibles y que las probabilidades de cada acción suman 1.

Valor del estado inicial calculado con el motor: **−19/576 ≈ −0.033** (ligera ventaja de la exploradora). Valor de cada primera acción de la exploradora: Moverse arriba 2/3, Moverse abajo 2/3, Moverse derecha 1/2, Correr −19/576, Disparar 2/9 y Esperar 2/3. A la exploradora le conviene empezar con Correr. Caminando nunca alcanza a cruzar, porque necesita avanzar 4 columnas y solo tiene 3 turnos. Por eso necesita que al menos un Correr salga bien o derrotar al goblin.

### Instrucciones para ejecutar

```bash
python test_puente.py           # pruebas de las reglas del puente
python consola.py --juego puente --semilla 7   # jugar el puente contra el goblin
python experimento_3.py         # experimento 3 en las dos opciones (semilla 2026)
python experimento_3.py 1000 7  # misma prueba con otra semilla
```

## 6. Experimento 3: tres PNJ contra dos personas simuladas

### Cómo se hizo

Se enfrentaron tres PNJ (minimax, voraz y al azar) contra dos personas simuladas (al azar y voraz), con 1000 partidas por combinación en cada opción. Los jugadores simulados están en `jugadores.py` y el experimento en `experimento_3.py`.

- **Al azar:** escoge cualquier acción legal, todas con la misma probabilidad. Usa un generador de números aleatorios aparte del de los dados, para no cambiar las tiradas.
- **Voraz:** solo mira el efecto inmediato de su acción. Para cada acción legal calcula el puntaje esperado del estado que queda justo después, con las probabilidades exactas del dado, y escoge la mejor (el PNJ el mayor, la persona el menor). En empate se queda con la primera según el orden de la tabla. El puntaje se mide desde el punto de vista del PNJ:
  - Cripta: PV del nigromante menos PV del paladín. Cuenta tanto el daño como la curación. El Escudo vale 0 porque no cambia los PV.
  - Puente: si la acción termina la partida vale ±100. Si no, se suma el daño que lleva la exploradora, se resta el daño que lleva el goblin y se restan las columnas que ha avanzado la exploradora. Moverse de lado o bloquear vale 0.
- **Minimax:** el mismo motor de `minimax.py`.

Los resultados se cuentan desde el punto de vista del PNJ: victoria significa que gana el PNJ y derrota que gana la persona. "Promedio" es el promedio de los resultados (+1, 0, −1) en las 1000 partidas. "Esperado" es el promedio exacto que darían infinitas partidas. Se calcula recorriendo el mismo árbol que minimax, pero siguiendo la acción que de verdad escoge cada jugador; el jugador al azar escoge cada acción con probabilidad 1/n. Con 1000 partidas el error estándar del promedio es de unos ±0.03, así que diferencias menores a unos 0.06 entre las dos columnas son normales.

### Resultados (semilla 2026)

**Cripta del nigromante**

| PNJ | Persona | Victorias | Empates | Derrotas | Promedio | Esperado |
| --- | --- | --- | --- | --- | --- | --- |
| Minimax | Al azar | 680 (68.0%) | 94 (9.4%) | 226 (22.6%) | +0.454 | +0.485 |
| Minimax | Voraz | 529 (52.9%) | 63 (6.3%) | 408 (40.8%) | +0.121 | +0.093 |
| Voraz | Al azar | 594 (59.4%) | 61 (6.1%) | 345 (34.5%) | +0.249 | +0.308 |
| Voraz | Voraz | 461 (46.1%) | 44 (4.4%) | 495 (49.5%) | −0.034 | −0.053 |
| Al azar | Al azar | 417 (41.7%) | 96 (9.6%) | 487 (48.7%) | −0.070 | −0.066 |
| Al azar | Voraz | 288 (28.8%) | 49 (4.9%) | 663 (66.3%) | −0.375 | −0.388 |

**Emboscada en el puente**

| PNJ | Persona | Victorias | Empates | Derrotas | Promedio | Esperado |
| --- | --- | --- | --- | --- | --- | --- |
| Minimax | Al azar | 983 (98.3%) | 0 | 17 (1.7%) | +0.966 | +0.955 |
| Minimax | Voraz | 450 (45.0%) | 0 | 550 (55.0%) | −0.100 | −0.033 |
| Voraz | Al azar | 967 (96.7%) | 0 | 33 (3.3%) | +0.934 | +0.922 |
| Voraz | Voraz | 412 (41.2%) | 0 | 588 (58.8%) | −0.176 | −0.109 |
| Al azar | Al azar | 949 (94.9%) | 0 | 51 (5.1%) | +0.898 | +0.900 |
| Al azar | Voraz | 206 (20.6%) | 0 | 794 (79.4%) | −0.588 | −0.612 |

### Análisis y conclusiones

1. **En las dos opciones y contra las dos personas, el orden es el mismo: minimax es mejor que voraz y voraz es mejor que al azar.** Es lo esperado: minimax mira la partida completa, el voraz solo el turno actual y el azar no mira nada.
2. **Minimax aprovecha los errores del rival.** En la cripta, con juego perfecto de ambos lados el estado inicial vale +0.026. Contra el paladín voraz, el nigromante minimax llega a +0.093 y contra el paladín al azar a +0.485. Minimax garantiza en promedio al menos el valor del estado inicial contra cualquier persona, y si la persona se equivoca saca más.
3. **Al voraz de la cripta le falta pensar en el futuro.** Nunca escoge Escudo, porque su efecto inmediato es 0, aunque proteja el siguiente golpe. También gasta Drenar vida en cuanto es la acción con más efecto inmediato, sin guardarla para cuando más sirve. Al final de la partida lo que importa es ganar y no el daño promedio, como muestra el ejemplo 3.1 del enunciado.
4. **En el puente, contra la exploradora al azar, todos los PNJ ganan más del 90%.** El goblin gana solo con que pasen los 6 turnos. La exploradora al azar pierde turnos moviéndose de lado, hacia atrás o esperando, y casi nunca logra cruzar.
5. **En el puente, la exploradora voraz juega igual de bien que la óptima.** Contra el goblin minimax el valor esperado es exactamente −0.033 (−19/576), el mismo valor que con juego perfecto de ambos lados (experimento 1). En este juego, lo que más avanza ahora (Correr) coincide con el mejor plan a largo plazo, así que mirar solo el efecto inmediato no le cuesta nada.
6. **El goblin voraz pierde más que el minimax** (−0.109 contra −0.033 frente a la exploradora voraz). Para el voraz, moverse para cerrarle el paso a la exploradora vale 0, así que solo ataca o dispara cuando puede. El minimax sí puede moverse a bloquear cuando eso vale más que atacar.
7. **La persona voraz es mucho más difícil que la persona al azar para cualquier PNJ**, en las dos opciones. Las diferencias entre los PNJ se notan contra ambas personas, pero el PNJ al azar es el que más sufre: en el puente pasa de ganar el 90% contra la exploradora al azar a ganar solo el 19% contra la voraz.
8. **Los promedios simulados coinciden con los esperados dentro del margen de error.** La combinación más alejada es el puente con PNJ minimax o voraz contra la exploradora voraz: unos 0.07, es decir, alrededor de 2 errores estándar. Con la semilla 7 esas mismas combinaciones dan −0.004 y −0.074, más cerca del valor exacto. La diferencia viene de la suerte de los dados en 1000 partidas y no de un error en las reglas.
9. **Empates:** en la cripta hay entre 4% y 10% (mismos PV al final). En el puente no hay empates, como dicen las reglas.
