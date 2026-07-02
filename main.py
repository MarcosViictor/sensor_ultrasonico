#!/usr/bin/env python3
"""
Leitor de distância - Sensor Ultrassônico JSN-SR04T 2.0 / AJ-SR04M
Raspberry Pi 3 - Modo Trigger/Echo tradicional (mesmo protocolo do HC-SR04)

Ligação:
  VCC  -> 5V do Raspberry Pi
  GND  -> GND do Raspberry Pi
  Trig -> GPIO23 (pino 16) - pode ligar direto, é uma SAÍDA do Pi (3.3V é suficiente)
  Echo -> GPIO24 (pino 18) - ATENÇÃO: o Echo do sensor sai em 5V!
          O GPIO do Raspberry Pi só aceita até 3.3V.
          É OBRIGATÓRIO usar um divisor de tensão no fio do Echo antes de ligar no Pi:

          Echo (5V) ---[ R1 = 1kΩ ]---+---[ R2 = 2kΩ ]--- GND
                                        |
                                     GPIO24 (Pi)

          Isso reduz o sinal de 5V para aproximadamente 3.3V, protegendo o GPIO.

Requisitos:
  sudo apt-get install python3-rpi.gpio
  (ou) pip3 install RPi.GPIO --break-system-packages
"""

import RPi.GPIO as GPIO
import time

# --- Configuração dos pinos (numeração BCM) ---
TRIG_PIN = 23
ECHO_PIN = 24

# Velocidade do som (cm/us) usada no cálculo: 340 m/s = 0.0343 cm/us
SOUND_SPEED_CM_PER_US = 0.0343

# Tempo máximo de espera pelo eco (evita travar se não houver retorno)
TIMEOUT = 0.04  # segundos (~ 6.8 m de alcance máximo teórico)


def setup():
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(TRIG_PIN, GPIO.OUT)
    GPIO.setup(ECHO_PIN, GPIO.IN)
    GPIO.output(TRIG_PIN, GPIO.LOW)
    print("Aguardando o sensor estabilizar...")
    time.sleep(2)


def medir_distancia():
    # Garante o pino de trigger em nível baixo antes de disparar
    GPIO.output(TRIG_PIN, GPIO.LOW)
    time.sleep(0.000002)  # 2 us

    # Pulso de disparo (o sensor recomenda pelo menos 10ms de largura)
    GPIO.output(TRIG_PIN, GPIO.HIGH)
    time.sleep(0.01)  # 10 ms
    GPIO.output(TRIG_PIN, GPIO.LOW)

    inicio_espera = time.time()
    pulso_inicio = inicio_espera
    # Espera o Echo subir (início do pulso)
    while GPIO.input(ECHO_PIN) == 0:
        pulso_inicio = time.time()
        if pulso_inicio - inicio_espera > TIMEOUT:
            return None  # timeout - sem leitura

    inicio_espera = time.time()
    pulso_fim = inicio_espera
    # Espera o Echo descer (fim do pulso)
    while GPIO.input(ECHO_PIN) == 1:
        pulso_fim = time.time()
        if pulso_fim - inicio_espera > TIMEOUT:
            return None  # timeout - sem leitura

    duracao = pulso_fim - pulso_inicio  # tempo em segundos
    duracao_us = duracao * 1_000_000    # converte para microssegundos

    distancia_cm = (duracao_us * SOUND_SPEED_CM_PER_US) / 2
    return distancia_cm


def main():
    setup()
    print("Iniciando leitura de distância (Ctrl+C para parar)...\n")
    try:
        while True:
            distancia = medir_distancia()
            if distancia is None:
                print("Sem leitura (timeout / fora de alcance)")
            else:
                print(f"Distância: {distancia:.1f} cm")
            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nEncerrando...")
    finally:
        GPIO.cleanup()


if __name__ == "__main__":
    main()