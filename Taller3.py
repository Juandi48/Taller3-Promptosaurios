# -*- coding: utf-8 -*-                       # Indica la codificación del archivo fuente (opcional en Python 3).
"""
Triqui (Tic-Tac-Toe) 3x3 con Minimax + poda Alfa-Beta.
Cumple:
 - Representación de tablero
 - Heurística de evaluación (ganar/perder/empate con preferencia por ganar rápido)
 - Generación de sucesores
 - Minimax con poda alfa-beta
 - Juego humano vs IA por consola
"""                                          # Cadena de documentación con el propósito del programa.

from typing import List, Tuple, Optional      # Importa tipos para anotaciones (listas, tuplas, opcional).
import math                                   # Importa funciones y constantes matemáticas (inf).
import random                                 # Importa utilidades de aleatoriedad (para desempatar jugadas).

# --------- Representación del estado ---------
# Índices del tablero:
#  0 | 1 | 2
# ---+---+---
#  3 | 4 | 5
# ---+---+---
#  6 | 7 | 8

WIN_LINES = [                                 # Todas las combinaciones de 3-en-línea que resultan en victoria.
    (0, 1, 2), (3, 4, 5), (6, 7, 8),          # Filas.
    (0, 3, 6), (1, 4, 7), (2, 5, 8),          # Columnas.
    (0, 4, 8), (2, 4, 6)                      # Diagonales.
]

def crear_tablero() -> List[str]:             # Define función que crea un tablero vacío.
    return [' '] * 9                          # Retorna lista de 9 espacios representando celdas vacías.

def imprimir_tablero(b: List[str]) -> None:   # Imprime el tablero de manera legible para el usuario.
    def celda(i):                             # Función interna para mostrar contenido de cada celda.
        return str(i + 1) if b[i] == ' ' else b[i]   # Si está vacía, muestra su número (1–9); si no, X/O.
    print()                                   # Línea en blanco para separar visualmente.
    print(f" {celda(0)} | {celda(1)} | {celda(2)} ") # Imprime la primera fila.
    print("---+---+---")                      # Separador visual.
    print(f" {celda(3)} | {celda(4)} | {celda(5)} ") # Imprime la segunda fila.
    print("---+---+---")                      # Separador visual.
    print(f" {celda(6)} | {celda(7)} | {celda(8)} ") # Imprime la tercera fila.
    print()                                   # Línea en blanco final.

def celdas_vacias(b: List[str]) -> List[int]: # Devuelve los índices de celdas disponibles.
    return [i for i, v in enumerate(b) if v == ' ']  # Recorre con enumerate y filtra las vacías.

def hay_ganador(b: List[str], jugador: str) -> bool: # Verifica si 'jugador' tiene una línea ganadora.
    return any(                                  # True si cualquiera de las líneas es completa por el jugador.
        all(b[i] == jugador for i in linea)      # all: todos los índices de la línea contienen la misma ficha.
        for linea in WIN_LINES                    # Recorre cada tripleta ganadora posible.
    )

def estado_terminal(b: List[str]) -> bool:        # Determina si el juego terminó.
    return (                                      # Termina si hay ganador X u O, o no quedan celdas.
        hay_ganador(b, 'X') or
        hay_ganador(b, 'O') or
        not celdas_vacias(b)
    )

# --------- Heurística ---------
def evaluar(b: List[str], ia: str, humano: str, profundidad: int) -> int:
    """
    Retorna la utilidad del estado:
    +10 - profundidad si gana la IA (prefiere ganar pronto),
    -10 + profundidad si gana el humano (prefiere perder tarde),
    0 en empate o cuando se aplica tope de profundidad y no hay ganador.
    """
    if hay_ganador(b, ia):                     # Si el tablero muestra victoria de la IA...
        return 10 - profundidad                # ...puntúa positivo, penalizando por tardanza.
    if hay_ganador(b, humano):                 # Si gana el humano...
        return -10 + profundidad               # ...puntúa negativo, premiando perder lo más tarde posible.
    return 0                                   # Empate o estado no terminal con tope.

# --------- Generación de sucesores ---------
def aplicar_jugada(b: List[str], idx: int, jugador: str) -> List[str]:
    nb = b.copy()                               # Copia el tablero para no modificar el original (inmutabilidad lógica).
    nb[idx] = jugador                           # Coloca la ficha del 'jugador' en la posición 'idx'.
    return nb                                   # Devuelve el nuevo estado de tablero.

# --------- Minimax con poda Alfa-Beta ---------
def minimax(b: List[str],
            maximizando: bool,
            ia: str,
            humano: str,
            alpha: int = -math.inf,
            beta: int = math.inf,
            profundidad: int = 0,
            tope: Optional[int] = None) -> Tuple[int, Optional[int]]:
    """
    Realiza búsqueda Minimax con poda alfa-beta.
    Retorna una tupla (valor, mejor_movimiento).
    - maximizando True: turno de la IA (quiere maximizar la utilidad).
    - maximizando False: turno del humano (minimiza la utilidad).
    - alpha y beta son los límites de poda.
    - profundidad cuenta niveles explorados.
    - tope permite limitar la profundidad (None = sin límite).
    """
    if estado_terminal(b) or (tope is not None and profundidad >= tope):  # Condición de fin: terminal o superó tope.
        return evaluar(b, ia, humano, profundidad), None                  # Devuelve evaluación y sin movimiento.

    if maximizando:                              # Rama de maximización (turno de la IA).
        mejor_valor = -math.inf                  # Inicializa el mejor valor al menor posible.
        mejor_mov = None                         # Aún no hay movimiento elegido.
        for idx in celdas_vacias(b):             # Itera sobre todas las jugadas legales.
            hijo = aplicar_jugada(b, idx, ia)    # Genera el estado resultante de jugar en 'idx'.
            valor, _ = minimax(                  # Llama recursivamente cambiando a modo minimizar (humano).
                hijo, False, ia, humano, alpha, beta, profundidad + 1, tope
            )
            if valor > mejor_valor:              # Si encontró un valor mejor...
                mejor_valor, mejor_mov = valor, idx  # ...actualiza el mejor valor y la jugada asociada.
            alpha = max(alpha, valor)            # Actualiza alfa (mejor opción garantizada para max).
            if beta <= alpha:                    # Si beta ≤ alfa, poda el resto de ramas (no pueden mejorar).
                break                            # Sale del bucle para esta rama.
        return mejor_valor, mejor_mov            # Devuelve el mejor valor y movimiento hallado.
    else:                                        # Rama de minimización (turno del humano).
        peor_valor = math.inf                    # Inicializa el peor valor al mayor posible.
        peor_mov = None                          # Sin movimiento elegido aún.
        for idx in celdas_vacias(b):             # Recorre posibles jugadas del humano.
            hijo = aplicar_jugada(b, idx, humano)# Genera el siguiente estado con jugada del humano.
            valor, _ = minimax(                  # Llama recursivamente para turno de la IA (maximizar).
                hijo, True, ia, humano, alpha, beta, profundidad + 1, tope
            )
            if valor < peor_valor:               # Si obtuvo un valor más bajo (peor para IA)...
                peor_valor, peor_mov = valor, idx# ...actualiza mínimo y jugada asociada.
            beta = min(beta, valor)              # Actualiza beta (mejor opción garantizada para min).
            if beta <= alpha:                    # Criterio de poda.
                break                            # Corta la exploración de esta rama.
        return peor_valor, peor_mov              # Devuelve el valor mínimo y su movimiento.

def mejor_jugada(b: List[str], ia: str, humano: str, tope: Optional[int] = None) -> int:
    mejor_valor = -math.inf                      # Acumula el mayor valor encontrado para la IA.
    candidatos = []                              # Lista de movimientos que alcanzan el mejor valor (para desempate).
    for idx in celdas_vacias(b):                 # Revisa cada casilla disponible como jugada candidata.
        hijo = aplicar_jugada(b, idx, ia)        # Simula jugar en esa casilla.
        valor, _ = minimax(                      # Evalúa la respuesta óptima del rival y el resultado.
            hijo, False, ia, humano, -math.inf, math.inf, 1, tope
        )
        if valor > mejor_valor:                  # Si supera el mejor valor actual...
            mejor_valor = valor                  # ...actualiza el mejor valor...
            candidatos = [idx]                   # ...y reinicia candidatos con este movimiento.
        elif valor == mejor_valor:               # Si empata el mejor valor...
            candidatos.append(idx)               # ...agrega la jugada para desempatar al azar.
    return random.choice(candidatos)             # Devuelve un movimiento entre los mejores para variar el juego.

# --------- Interacción con el usuario ---------
def pedir_movimiento(b: List[str]) -> int:
    while True:                                  # Bucle hasta recibir una entrada válida.
        try:                                     # Maneja entradas no numéricas con try/except.
            val = input("Elige una casilla (1-9): ").strip() # Pide número de casilla y elimina espacios.
            idx = int(val) - 1                   # Convierte a entero y ajusta a índice 0..8.
            if idx not in range(9):              # Valida que esté en el rango permitido.
                print("Debe ser un número entre 1 y 9.")
                continue                         # Repite solicitud si es inválido.
            if b[idx] != ' ':                    # Verifica que la celda no esté ocupada.
                print("Esa casilla ya está ocupada.")
                continue                         # Si ocupada, vuelve a pedir.
            return idx                           # Si todo ok, retorna el índice elegido.
        except ValueError:                       # Captura errores de conversión a entero.
            print("Entrada inválida. Intenta de nuevo.")

def jugar():                                     # Función principal del flujo del juego.
    print("\n=== Triqui con IA (Minimax + Alfa-Beta) ===")  # Título del juego.
    humano = ''                                  # Inicializa la ficha del humano.
    while humano not in ['X', 'O']:              # Bucle para asegurar que elija X u O.
        humano = input("¿Quieres ser X o O? (X empieza): ").strip().upper()  # Solicita elección.
    ia = 'O' if humano == 'X' else 'X'           # Asigna a la IA la ficha opuesta.
    turno_ia = (humano == 'O')                   # Si humano elige O, entonces la IA comienza.

    tope_profundidad = None                      # Profundidad máxima (None = explora completo en 3x3).
    tablero = crear_tablero()                    # Crea un tablero vacío.
    imprimir_tablero(tablero)                    # Muestra el tablero inicial.

    while True:                                  # Bucle principal de turnos hasta que termine el juego.
        if turno_ia:                             # Si es el turno de la IA...
            print("Turno de la IA...")           # Mensaje informativo.
            mov = mejor_jugada(tablero, ia, humano, tope_profundidad)  # Calcula la mejor jugada.
            tablero[mov] = ia                    # Coloca la ficha de la IA en el tablero.
        else:                                    # Si es el turno del humano...
            print("Tu turno.")                   # Mensaje informativo.
            mov = pedir_movimiento(tablero)      # Pide al usuario una casilla válida.
            tablero[mov] = humano                # Coloca la ficha del humano.

        imprimir_tablero(tablero)                # Muestra el tablero actualizado.

        if hay_ganador(tablero, ia):             # Verifica si la IA ganó tras su jugada.
            print("La IA ha ganado. ¡Buen intento!")  # Mensaje de fin de juego.
            break                                # Sale del bucle principal.
        if hay_ganador(tablero, humano):         # Verifica si el humano ganó tras su jugada.
            print("¡Has ganado! 🎉")             # Mensaje de victoria para el jugador.
            break                                # Termina el juego.
        if not celdas_vacias(tablero):           # Si no quedan celdas libres, es empate.
            print("Es un empate.")               # Mensaje de empate.
            break                                # Cierra el juego.

        turno_ia = not turno_ia                  # Alterna el turno para la siguiente iteración.

if __name__ == "__main__":                       # Punto de entrada cuando se ejecuta como script.
    jugar()                                      # Llama a la función principal para iniciar el juego.
