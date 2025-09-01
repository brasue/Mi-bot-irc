#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import socket
import threading
import time
import random
import json
import os
import sys
from datetime import datetime

# Configuración del bot
SERVER = "irc.chatemos.org"
PORT = 6667
NICKNAME = "persytrivia"
PASSWORD = "foreveralone"
CHANNEL = "#persyvall"

# Archivos de datos
PREGUNTAS_FILE = "preguntas.json"
PUNTOS_FILE = "puntos.json"
LOG_FILE = "logs/trivia.log"

# Estados de la trivia
trivia_activa = False
pregunta_actual = None
respuesta_actual = None
timer_pregunta = None
ultima_pregunta_time = 0
pistas_activas = {}
preguntas = []
puntos_data = {}

# Cargar datos
def cargar_preguntas():
    try:
        with open(PREGUNTAS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error cargando preguntas: {e}")
        return []

def cargar_puntos():
    try:
        with open(PUNTOS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def guardar_puntos():
    with open(PUNTOS_FILE, 'w', encoding='utf-8') as f:
        json.dump(puntos_data, f, indent=4, ensure_ascii=False)

# Sistema de logging
def log_msg(mensaje):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {mensaje}\n")

# Conexión IRC
def conectar_irc():
    irc = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    irc.settimeout(300)
    try:
        irc.connect((SERVER, PORT))
    except Exception as e:
        log_msg(f"Error conectando al servidor: {e}")
        raise e

    irc.send(f"USER {NICKNAME} 0 * :PersyTrivia Bot\n".encode('utf-8'))
    irc.send(f"NICK {NICKNAME}\n".encode('utf-8'))
    time.sleep(2)
    
    # Identificar con NickServ si hay contraseña
    if PASSWORD:
        irc.send(f"PRIVMSG NickServ :IDENTIFY {PASSWORD}\n".encode('utf-8'))
        time.sleep(2)
    
    # Unirse al canal
    irc.send(f"JOIN {CHANNEL}\n".encode('utf-8'))
    log_msg(f"Conectado a {SERVER} y unido a {CHANNEL}")
    return irc

# Envío de mensajes
def enviar_mensaje(irc, mensaje):
    try:
        irc.send(f"PRIVMSG {CHANNEL} :{mensaje}\n".encode('utf-8'))
        log_msg(f"ENVIADO: {mensaje}")
    except Exception as e:
        log_msg(f"Error enviando mensaje: {e}")

# Sistema de preguntas
def hacer_pregunta(irc):
    global pregunta_actual, respuesta_actual, ultima_pregunta_time, pistas_activas
    
    if not preguntas:
        enviar_mensaje(irc, "❌ No hay preguntas disponibles. Agrega más preguntas al archivo preguntas.json.")
        return
    
    pregunta_data = random.choice(preguntas)
    pregunta_actual = pregunta_data["pregunta"]
    respuesta_actual = pregunta_data["respuesta"].lower()
    ultima_pregunta_time = time.time()
    
    enviar_mensaje(irc, f"❓ Pregunta: {pregunta_actual}")
    enviar_mensaje(irc, f"💡 Tienes 30 segundos. Escribe tu respuesta en el chat.")
    
    # Iniciar temporizador
    pistas_activas[CHANNEL] = (pregunta_actual, respuesta_actual)
    timer = threading.Timer(30.0, tiempo_agotado, [irc])
    timer.start()

def tiempo_agotado(irc):
    global pregunta_actual, respuesta_actual, pistas_activas
    
    if pregunta_actual:
        enviar_mensaje(irc, f"⏰ Tiempo agotado! La respuesta correcta era: {respuesta_actual}")
        pregunta_actual = None
        respuesta_actual = None
        pistas_activas.pop(CHANNEL, None)

# Sistema de puntos
def dar_punto(usuario):
    puntos_actuales = puntos_data.get(usuario, 0)
    puntos_data[usuario] = puntos_actuales + 1
    guardar_puntos()
    return puntos_data[usuario]

# Comandos de trivia
def iniciar_trivia(irc):
    global trivia_activa
    if trivia_activa:
        enviar_mensaje(irc, "⚠️ La trivia ya está en curso.")
        return
    
    trivia_activa = True
    enviar_mensaje(irc, "🎉 ¡Trivia iniciada! Preparando primera pregunta...")
    time.sleep(2)
    hacer_pregunta(irc)

def detener_trivia(irc):
    global trivia_activa, pregunta_actual, respuesta_actual
    
    trivia_activa = False
    pregunta_actual = None
    respuesta_actual = None
    enviar_mensaje(irc, "🛑 Trivia detenida. Usa !jugar para reiniciar.")

# Procesamiento de mensajes
def procesar_mensaje(irc, usuario, mensaje):
    global trivia_activa, pregunta_actual, respuesta_actual
    
    mensaje_lower = mensaje.lower()
    
    # Comandos generales
    if mensaje_lower == "!jugar":
        iniciar_trivia(irc)
    elif mensaje_lower == "!detener":
        detener_trivia(irc)
    elif mensaje_lower == "!puntos":
        puntos_usuario = puntos_data.get(usuario, 0)
        enviar_mensaje(irc, f"📊 {usuario}: Tienes {puntos_usuario} puntos.")
    elif mensaje_lower == "!top":
        top_5 = sorted(puntos_data.items(), key=lambda x: x[1], reverse=True)[:5]
        top_str = " | ".join([f"{u}: {p}" for u, p in top_5])
        enviar_mensaje(irc, f"🏆 Top 5: {top_str}")
    elif mensaje_lower == "!estado":
        estado = "activa" if trivia_activa else "inactiva"
        enviar_mensaje(irc, f"ℹ️ Trivia {estado}. Pregunta actual: {'sí' if pregunta_actual else 'no'}")
    
    # Respuestas a preguntas
    if trivia_activa and pregunta_actual and respuesta_actual:
        if mensaje_lower == respuesta_actual.lower():
            puntos_totales = dar_punto(usuario)
            enviar_mensaje(irc, f"✅ ¡Correcto {usuario}! +1 punto. Total: {puntos_totales}")
            pregunta_actual = None
            respuesta_actual = None
            time.sleep(3)
            if trivia_activa:
                hacer_pregunta(irc)

# Bucle principal del bot
def bot_loop():
    global preguntas, puntos_data
    
    preguntas = cargar_preguntas()
    puntos_data = cargar_puntos()
    
    while True:
        try:
            irc = conectar_irc()
            log_msg("Conectado al servidor IRC")
            print("Conectado al servidor IRC")
            
            # Bucle de recepción de mensajes
            while True:
                try:
                    data = irc.recv(2048).decode('utf-8', errors='ignore')
                    if not data:
                        continue
                    
                    lines = data.split('\n')
                    for line in lines:
                        line = line.strip()
                        if line == '':
                            continue
                        
                        # Responder a PING para mantener la conexión
                        if line.startswith('PING'):
                            pong_msg = 'PONG ' + line.split()[1] + '\n'
                            irc.send(pong_msg.encode('utf-8'))
                            log_msg(f"Enviado PONG: {line}")
                        
                        # Procesar mensajes del canal
                        if 'PRIVMSG' in line and CHANNEL in line:
                            try:
                                partes = line.split(':', 2)
                                usuario = partes[1].split('!')[0]
                                mensaje = partes[2].strip()
                                
                                log_msg(f"RECIBIDO de {usuario}: {mensaje}")
                                procesar_mensaje(irc, usuario, mensaje)
                            except IndexError as e:
                                log_msg(f"Error procesando mensaje: {e} - Linea: {line}")
                                continue
                except socket.timeout:
                    continue
                except Exception as e:
                    log_msg(f"Error en recepción: {e}")
                    break
        
        except (ConnectionResetError, socket.timeout, socket.error) as e:
            log_msg(f"Error de conexión: {e}. Reconectando en 10 segundos...")
            time.sleep(10)
        except Exception as e:
            log_msg(f"Error crítico: {e}. Reconectando en 30 segundos...")
            time.sleep(30)

if __name__ == "__main__":
    print("Iniciando PersyTrivia Bot...")
    print("Presiona Ctrl+C para detener.")
    bot_loop()
