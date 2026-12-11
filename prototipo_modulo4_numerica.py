#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROTOTIPO - MÓDULO 4: CALCULADORA DE INTEGRACIÓN NUMÉRICA Y TABLA COMPARATIVA
Proyecto: Integrales en la Ingeniería Metalúrgica y de Materiales

Funcionalidades:
  1. Ingreso de tabla de puntos (x_i, y_i) equidistante (manual o casos precargados).
  2. Cálculo de área/integral mediante Regla del Trapecio Compuesta.
  3. Cálculo de área/integral mediante Regla de Simpson 1/3 Compuesta.
  4. Cálculo de error absoluto y error relativo porcentual (frente a valor exacto o referencia).
  5. Generación de tabla comparativa detallada paso a paso y cálculo de volumen/masa en pilas.
  6. Verificación analítica del Caso 2 (Percolación en pila de lixiviación).
"""

import math
from typing import List, Tuple, Optional


def calcular_trapecio(xs: List[float], ys: List[float]) -> Tuple[float, float]:
    """
    Calcula la integral definida mediante la Regla del Trapecio Compuesta:
        T = (h / 2) * [y_0 + 2*(y_1 + ... + y_{n-1}) + y_n]
    Retorna: (resultado_T, ancho_paso_h)
    """
    n = len(xs) - 1
    if n < 1:
        raise ValueError("Se requieren al menos 2 puntos (n >= 1 subintervalo).")
    h = (xs[-1] - xs[0]) / n
    # Verificar equidistancia
    for i in range(n):
        if not math.isclose(xs[i + 1] - xs[i], h, rel_tol=1e-5, abs_tol=1e-7):
            raise ValueError("Los puntos x_i deben ser equidistantes para aplicar paso h constante.")
    suma_intermedios = sum(ys[1:-1])
    T = (h / 2.0) * (ys[0] + 2.0 * suma_intermedios + ys[-1])
    return T, h


def calcular_simpson_1_3(xs: List[float], ys: List[float]) -> Tuple[float, float]:
    """
    Calcula la integral definida mediante la Regla de Simpson 1/3 Compuesta:
        S = (h / 3) * [y_0 + 4*(y_impares) + 2*(y_pares) + y_n]
    Requiere n par (número impar de puntos).
    Retorna: (resultado_S, ancho_paso_h)
    """
    n = len(xs) - 1
    if n < 2 or n % 2 != 0:
        raise ValueError("La Regla de Simpson 1/3 requiere un número PAR de subintervalos (n par).")
    h = (xs[-1] - xs[0]) / n
    for i in range(n):
        if not math.isclose(xs[i + 1] - xs[i], h, rel_tol=1e-5, abs_tol=1e-7):
            raise ValueError("Los puntos x_i deben ser equidistantes.")
    suma_impares = sum(ys[i] for i in range(1, n, 2))
    suma_pares = sum(ys[i] for i in range(2, n - 1, 2))
    S = (h / 3.0) * (ys[0] + 4.0 * suma_impares + 2.0 * suma_pares + ys[-1])
    return S, h


def imprimir_tabla_puntos(xs: List[float], ys: List[float]) -> None:
    """Imprime la tabla de nodos (x_i, y_i) con sus pesos de Trapecio y Simpson."""
    n = len(xs) - 1
    print("\n" + "=" * 68)
    print(f"{'i':^5} | {'x_i (m)':^12} | {'y_i (m)':^12} | {'Peso Trap.':^12} | {'Peso Simp.':^12}")
    print("-" * 68)
    for i, (x, y) in enumerate(zip(xs, ys)):
        w_trap = 1 if (i == 0 or i == n) else 2
        if i == 0 or i == n:
            w_simp = 1
        elif i % 2 == 1:
            w_simp = 4
        else:
            w_simp = 2
        print(f"{i:^5d} | {x:^12.4f} | {y:^12.4f} | {w_trap:^12d} | {w_simp:^12d}")
    print("=" * 68)


def generar_tabla_comparativa(
    titulo: str,
    xs: List[float],
    ys: List[float],
    valor_exacto: Optional[float] = None,
    unidad: str = "m²"
) -> Tuple[float, float]:
    """
    Ejecuta Trapecio y Simpson, calcula errores y despliega la tabla comparativa.
    Si no existe valor analítico exacto, toma Simpson 1/3 como referencia de mayor orden O(h^4).
    """
    print(f"\n>>> ANÁLISIS NUMÉRICO: {titulo}")
    imprimir_tabla_puntos(xs, ys)

    T, h = calcular_trapecio(xs, ys)
    S, _ = calcular_simpson_1_3(xs, ys)
    n = len(xs) - 1

    referencia = valor_exacto if valor_exacto is not None else S
    etiqueta_ref = "Valor Analítico Exacto" if valor_exacto is not None else "Referencia (Simpson 1/3)"

    err_abs_T = abs(referencia - T)
    err_rel_T = (err_abs_T / abs(referencia)) * 100.0 if referencia != 0 else 0.0

    err_abs_S = abs(referencia - S)
    err_rel_S = (err_abs_S / abs(referencia)) * 100.0 if referencia != 0 else 0.0

    print(f"Parámetros de discretización: [a, b] = [{xs[0]}, {xs[-1]}], n = {n} subintervalos, h = {h:.4f}")
    print("\n" + "+" + "-" * 78 + "+")
    print(f"| {'MÉTODO NUMÉRICO':<28} | {'RESULTADO (' + unidad + ')':>16} | {'ERROR ABS.':>12} | {'ERROR REL. (%)':>12} |")
    print("+" + "-" * 78 + "+")
    if valor_exacto is not None:
        print(f"| {'Analítico (Referencia)':<28} | {valor_exacto:>16.4f} | {'0.0000':>12} | {'0.00 %':>12} |")
    print(f"| {'Regla del Trapecio (n=' + str(n) + ')':<28} | {T:>16.4f} | {err_abs_T:>12.4f} | {err_rel_T:>11.2f}% |")
    print(f"| {'Regla de Simpson 1/3 (n=' + str(n) + ')':<28} | {S:>16.4f} | {err_abs_S:>12.4f} | {err_rel_S:>11.2f}% |")
    print("+" + "-" * 78 + "+")
    print(f"Nota: Errores calculados respecto a: {etiqueta_ref} = {referencia:.4f} {unidad}.")
    return T, S


def verificar_caso_2_percolacion(a: float = 0.0, b: float = 1.0, factor_escala: float = 10.0) -> None:
    """
    Verifica la integral analítica del Caso 2 (Percolación en pila de lixiviación):
        ∫ x / ((x + 1)(x^2 + 1)) dx = -1/2 ln|x + 1| + 1/4 ln(x^2 + 1) + 1/2 arctan(x) + C
    """
    def F(x: float) -> float:
        return -0.5 * math.log(abs(x + 1.0)) + 0.25 * math.log(x**2 + 1.0) + 0.5 * math.atan(x)

    integral_unitaria = F(b) - F(a)
    volumen_m3 = factor_escala * integral_unitaria
    volumen_litros = volumen_m3 * 1000.0

    print("\n>>> VERIFICACIÓN CASO 2: PERCOLACIÓN EN PILA DE LIXIVIACIÓN")
    print(f"Límites de integración: a = {a} m, b = {b} m | Ancho efectivo de celda L = {factor_escala} m")
    print(f"F({b}) = {F(b):.6f}  |  F({a}) = {F(a):.6f}")
    print(f"Integral unitaria F({b}) - F({a}) = {integral_unitaria:.6f} m²")
    print(f"Volumen percolado V = {volumen_m3:.2f} m³ = {volumen_litros:.0f} litros")


def ejecutar_demostracion_completa() -> None:
    """Ejecuta todos los casos del informe de Fardy Davis para verificación inmediata."""
    # 1. Caso 2: Percolación en pila
    verificar_caso_2_percolacion(a=0.0, b=1.0, factor_escala=10.0)

    # 2. Validación con Ejercicio 1 (Plancha metálica y = -x^2 + 4 en [-2, 2], n = 4)
    xs_ej1 = [-2.0, -1.0, 0.0, 1.0, 2.0]
    ys_ej1 = [-x**2 + 4.0 for x in xs_ej1]
    exacto_ej1 = 32.0 / 3.0  # 10.6667 m²
    generar_tabla_comparativa(
        titulo="Validación con Ejercicio 1 (Plancha parabólica y = -x² + 4, n = 4)",
        xs=xs_ej1,
        ys=ys_ej1,
        valor_exacto=exacto_ej1,
        unidad="m²"
    )

    # 3. Aplicación a Pila Irregular de Mineral (h = 1.0 m, n = 6, L = 20.0 m, rho = 1.80 t/m³)
    xs_pila = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    ys_pila = [0.00, 2.20, 3.65, 3.60, 3.65, 2.20, 0.00]
    T_pila, S_pila = generar_tabla_comparativa(
        titulo="Aplicación a Pila Irregular de Mineral (Levantamiento transversal, n = 6)",
        xs=xs_pila,
        ys=ys_pila,
        valor_exacto=None,
        unidad="m²"
    )

    longitud_pila = 20.0  # metros
    densidad_mineral = 1.80  # t/m³
    volumen_pila = S_pila * longitud_pila
    masa_pila = volumen_pila * densidad_mineral
    print(f"\n>>> CUBICACIÓN DE PILA IRREGULAR (Longitud L = {longitud_pila:.1f} m, Densidad ρ = {densidad_mineral:.2f} t/m³):")
    print(f"  - Área transversal (Trapecio):   {T_pila:.2f} m²")
    print(f"  - Área transversal (Simpson 1/3): {S_pila:.3f} m²")
    print(f"  - Volumen total estimado (V):    {volumen_pila:.1f} m³")
    print(f"  - Masa total de mineral (m):     {masa_pila:.0f} t (toneladas métricas)")


def menu_interactivo() -> None:
    """Menú interactivo para ingresar nuevos datos (x, y) o ejecutar los casos del informe."""
    while True:
        print("\n" + "*" * 68)
        print("  PROTOTIPO - MÓDULO 4: INTEGRACIÓN NUMÉRICA (TRAPECIO Y SIMPSON)")
        print("*" * 68)
        print("1. Ejecutar demostración completa del informe (Caso 2, Validación Ej. 1 y Pila Irregular)")
        print("2. Ingresar una nueva tabla de puntos (x, y) manualmente")
        print("3. Salir")
        opcion = input("Seleccione una opción (1-3): ").strip()

        if opcion == "1":
            ejecutar_demostracion_completa()
        elif opcion == "2":
            try:
                n = int(input("Ingrese el número de subintervalos n (debe ser PAR para Simpson 1/3, ej. 4, 6): "))
                if n < 2 or n % 2 != 0:
                    print("Error: n debe ser un entero par mayor o igual a 2.")
                    continue
                xs, ys = [], []
                print(f"Ingrese los {n + 1} pares de puntos equidistantes (x_i, y_i):")
                for i in range(n + 1):
                    xi = float(input(f"  x[{i}] = "))
                    yi = float(input(f"  y[{i}] = "))
                    xs.append(xi)
                    ys.append(yi)
                ref_str = input("¿Conoce el valor analítico exacto? (Ingrese número o presione Enter para omitir): ").strip()
                val_exacto = float(ref_str) if ref_str else None
                generar_tabla_comparativa("Cálculo Personalizado del Usuario", xs, ys, valor_exacto=val_exacto)
            except Exception as exc:
                print(f"Error en los datos ingresados: {exc}")
        elif opcion == "3":
            print("Finalizando Módulo 4. ¡Éxitos en la sustentación!")
            break
        else:
            print("Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    # Ejecuta automáticamente la verificación al iniciar y luego abre el menú interactivo
    ejecutar_demostracion_completa()
    # Descomente la siguiente línea si desea interacción por consola tras la verificación:
    menu_interactivo()
    
