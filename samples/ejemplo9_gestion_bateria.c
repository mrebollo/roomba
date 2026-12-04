/**
 * Ejemplo 9: Gestión Básica de Batería
 * 
 * Un robot debe regresar a la base cuando la batería baje demasiado.
 * Este ejemplo muestra cómo detectar batería baja y recargar usando
 * una máquina de estados simple.
 */

#include "simula.h"
#include <math.h>
#include <stdio.h>

// Coordenadas de la base
int base_x, base_y;

void inicializar() {
    rmb_awake(&base_x, &base_y);
    printf("Base en posicion (%d, %d)\n", base_x, base_y);
}

void comportamiento() {
    // Variable estática local: se inicializa solo una vez y mantiene su valor
    // entre llamadas consecutivas a comportamiento(). Es privada a esta función.
    static int estado = 0;
    sensor_t pos = rmb_state();
    float bateria = rmb_battery();
    
    // Si bateria baja y no estamos regresando, cambia estado
    if (bateria < 150 && estado == 0) {
        estado = 1;  // Cambiar a REGRESANDO
        printf("Bateria baja! Regresando a base...\n");
    }
    
    if (estado == 0) {
        // EXPLORANDO: movimiento normal
        if (rmb_bumper()) {
            rmb_turn(M_PI / 2);
        } else {
            rmb_forward();
        }
    } else {
        // REGRESANDO: volver a la base
        if (pos.x == base_x && pos.y == base_y) {
            // Estamos en la base
            if (bateria < 950) {
                rmb_load();  // Recargar
            } else {
                // Bateria llena, volver a explorar
                estado = 0;
                printf("Bateria recargada!\n");
            }
        } else {
            // Ir hacia la base con rebotes simples
            if (rmb_bumper()) {
                rmb_turn(M_PI / 2);
            } else {
                rmb_forward();
            }
        }
    }
}

void finalizar() {
    printf("Simulacion terminada. Bateria final: %.1f\n", rmb_battery());
    visualize();
}

int main() {
    configure(inicializar, comportamiento, finalizar, 1000);
    run();
    return 0;
}
