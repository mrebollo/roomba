/**
 * Ejemplo 8: Seguimiento de Estadísticas con Finalizar
 * 
 * Usa variables globales para mantener estadísticas
 * porque se usan tanto en comportamiento() como en finalizar().
 */

#include "simula.h"
#include <math.h>
#include <stdio.h>

// Variables globales para estadísticas
int pasos_totales = 0;
int colisiones = 0;
int limpiezas = 0;

void inicializar() {
    int x, y;
    rmb_awake(&x, &y);
}

void comportamiento() {
    if (rmb_ifr() > 0) {
        rmb_clean();
        limpiezas++;
    } else if (rmb_bumper()) {
        rmb_turn(M_PI / 2);
        colisiones++;
    } else {
        rmb_forward();
        pasos_totales++;
    }
}

void finalizar() {
    printf("\n=== Estadisticas de la Mision ===\n");
    printf("Pasos realizados: %d\n", pasos_totales);
    printf("Colisiones: %d\n", colisiones);
    printf("Limpiezas: %d\n", limpiezas);
    printf("Bateria final: %.1f\n", rmb_battery());
    printf("Eficiencia: %.2f limpiezas/paso\n", 
           (float)limpiezas / pasos_totales);
    
    visualize();
}

int main() {
    configure(inicializar, comportamiento, finalizar, 1000);
    run();
    return 0;
}
