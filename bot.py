import irc.bot
import random
import time
import threading
import os

class JuegoExtincion:
    def __init__(self):
        self.en_curso = False
        self.jugadores = []
        self.temporizador = None
        self.hilo_extincion = None
        self.mensajes_eliminacion = [
            "lo secuestró el negro del WhatsApp y ha sido eliminado.",
            "lo violó una jirafa y ha sido eliminado.",
            "le cayó un meteorito en la cabeza mientras caminaba por la calle y ha sido eliminado.",
            "lo agarraron 5 gordas en tanga, lo ahogaron con su grasa y ha sido eliminado.",
            "lo atropelló un auto y ha sido eliminado.",
            "le cayó ácido en la cara y ha sido eliminado.",
            "lo mandaron a volar al espacio exterior y ha sido eliminado.",
            "lo obligaron a casarse (la peor tortura que hay) y ha sido eliminado.",
            "le dieron un beso tóxico y ha sido eliminado.",
        ]

    def agregar_eliminacion(self, mensaje):
        self.mensajes_eliminacion.append(mensaje)

    def iniciar_extincion(self, c, channel):
        if len(self.jugadores) < 2:
            c.privmsg(channel, "El juego de Extinción necesita al menos 2 jugadores. Partida cancelada.")
            self.reiniciar()
            return

        c.privmsg(channel, "¡La extinción ha comenzado! A ver quién sobrevive...")
        self.hilo_extincion = threading.Thread(target=self.proceso_extincion, args=(c, channel))
        self.hilo_extincion.start()

    def proceso_extincion(self, c, channel):
        while len(self.jugadores) > 1:
            time.sleep(10)
            if not self.en_curso:
                return

            nick_eliminado = random.choice(self.jugadores)
            self.jugadores.remove(nick_eliminado)

            mensaje = random.choice(self.mensajes_eliminacion)
            c.privmsg(channel, f"A {nick_eliminado} {mensaje}")

        time.sleep(5)
        if len(self.jugadores) == 1:
            ganador = self.jugadores[0]
            c.privmsg(channel, f"¡Felicidades, {ganador} has sobrevivido a la extinción!")
        self.reiniciar()

    def reiniciar(self):
        self.en_curso = False
        self.jugadores = []
        if self.temporizador:
            self.temporizador.cancel()
        if self.hilo_extincion and self.hilo_extincion.is_alive():
            self.hilo_extincion = None

class SistemaBesos:
    def __init__(self):
        self.tipos_besos = {
            "1": "👄 {destinatario} recibió un beso suave de {remitente}",
            "2": "😘 {destinatario} recibió un beso apasionado de {remitente}",
            "3": "👅 {destinatario} recibió un beso francés de {remitente}",
            "4": "👃 {destinatario} recibió un beso esquimal de {remitente}"
        }

    def enviar_beso(self, remitente, destinatario, tipo):
        if tipo in self.tipos_besos:
            return self.tipos_besos[tipo].format(destinatario=destinatario, remitente=remitente)
        return None

class SistemaRegalos:
    def __init__(self):
        self.regalos_pendientes = {}
        self.regalos_disponibles = []  # Lista vacía - solo lo que agreguen usuarios

    def agregar_regalo(self, regalo):
        self.regalos_disponibles.append(regalo)

    def enviar_regalo(self, remitente, destinatario):
        if not self.regalos_disponibles:
            return "No hay regalos disponibles. Usa !agregar regalo <regalo>"
        regalo = random.choice(self.regalos_disponibles)
        self.regalos_pendientes[destinatario] = {
            'remitente': remitente,
            'regalo': regalo,
            'timestamp': time.time()
        }
        return regalo

    def recibir_regalo(self, destinatario):
        if destinatario in self.regalos_pendientes:
            regalo_info = self.regalos_pendientes.pop(destinatario)
            return regalo_info
        return None

    def rechazar_regalo(self, destinatario):
        if destinatario in self.regalos_pendientes:
            self.regalos_pendientes.pop(destinatario)
            return True
        return False

class BotIRC(irc.bot.SingleServerIRCBot):
    def __init__(self, channel, nickname, password, server, port=6667):
        irc.bot.SingleServerIRCBot.__init__(self, [(server, port, password)], nickname, nickname)
        self.channel = channel
        self.nickname = nickname
        self.last_seen = {}
        
        self.juego_extincion = JuegoExtincion()
        self.sistema_besos = SistemaBesos()
        self.sistema_regalos = SistemaRegalos()
        
        # Listas vacías - solo contenido agregado por usuarios
        self._destino_frases = [
            "morirá aplastado por 5 gordas en tanga.",
            "morirá atragantado con un consolador de 40 cm.",
            "morirá siendo violado en una orgía de caballos homosexuales.",
            "su destino final será casarse (la peor de las torturas que hay).",
            "se convertirá en garrapata y será aplastado.",
            "el negro del WhatsApp vendrá por él/ella.",
            "5 viejas de 90 años te violarán y tú lo disfrutarás.",
            "será encontrado en la basura, con el miembro cortado.",
            "se le inflará el papo hasta estallar.",
            "lo violará un travesti hasta que ya no pueda más, pero él/ella lo disfrutará.",
            "será castigado a nalgadas con una tabla negra.",
            "se casará con un burro travesti."
        ]
        
        self._chistes = []  # Lista vacía
        self._chismes = []  # Lista vacía

    def on_welcome(self, c, e):
        print(f"Conectado al canal: {self.channel}")
        c.join(self.channel)

    def on_join(self, c, e):
        nick = e.source.nick
        # Dar voz automáticamente
        c.mode(self.channel, "+v {}".format(nick))
        # Saludo genérico
        c.privmsg(self.channel, f"bienvenido a la sala {nick} ^^")

    def on_quit(self, c, e):
        nick = e.source.nick
        c.privmsg(self.channel, f"adiós {nick} cuídate ^^")

    def on_privmsg(self, c, e):
        # Redirigir todos los PVs a corazon_merengue
        mensaje = e.arguments[0]
        remitente = e.source.nick
        c.privmsg("corazon_merengue", f"📩 PV de {remitente}: {mensaje}")

    def on_pubmsg(self, c, e):
        sender_nick = e.source.nick
        self.last_seen[sender_nick] = time.time()

        full_msg = e.arguments[0].strip()
        msg = full_msg.lower()

        # SOLO !comandos va al PV
        if msg == "!comandos":
            self.mostrar_comandos_pv(c, sender_nick)
            return

        # COMANDOS DE JUEGOS
        elif msg == "!juegos":
            c.privmsg(self.channel, "🎮 Juegos disponibles:")
            c.privmsg(self.channel, "  !extincion - Juego de supervivencia")
            c.privmsg(self.channel, "  !empezarextincion - Iniciar partida")
            c.privmsg(self.channel, "  !unirseextincion - Unirse a partida")
            return

        elif msg == "!extincion":
            c.privmsg(self.channel, "☠️ Comandos del juego 'Extinción':")
            c.privmsg(self.channel, "  !empezarextincion - Inicia partida")
            c.privmsg(self.channel, "  !unirseextincion - Únete a la partida")
            c.privmsg(self.channel, "  !reiniciarextincion - Reinicia juego")
            c.privmsg(self.channel, "  !agregar juego extincion <texto> - Agrega forma de extinción")
            return

        # SISTEMA DE BESOS
        elif msg.startswith("!besos1"):
            partes = full_msg.split()
            if len(partes) >= 2:
                destinatario = partes[1]
                mensaje = self.sistema_besos.enviar_beso(sender_nick, destinatario, "1")
                if mensaje:
                    c.privmsg(self.channel, mensaje)
            return

        elif msg.startswith("!besos2"):
            partes = full_msg.split()
            if len(partes) >= 2:
                destinatario = partes[1]
                mensaje = self.sistema_besos.enviar_beso(sender_nick, destinatario, "2")
                if mensaje:
                    c.privmsg(self.channel, mensaje)
            return

        elif msg.startswith("!besos3"):
            partes = full_msg.split()
            if len(partes) >= 2:
                destinatario = partes[1]
                mensaje = self.sistema_besos.enviar_beso(sender_nick, destinatario, "3")
                if mensaje:
                    c.privmsg(self.channel, mensaje)
            return

        elif msg.startswith("!besos4"):
            partes = full_msg.split()
            if len(partes) >= 2:
                destinatario = partes[1]
                mensaje = self.sistema_besos.enviar_beso(sender_nick, destinatario, "4")
                if mensaje:
                    c.privmsg(self.channel, mensaje)
            return

        # SISTEMA DE REGALOS
        elif msg.startswith("!regalo"):
            partes = full_msg.split()
            if len(partes) >= 2:
                destinatario = partes[1]
                if destinatario == sender_nick:
                    c.privmsg(self.channel, "No puedes enviarte regalos a ti mismo.")
                    return
                regalo = self.sistema_regalos.enviar_regalo(sender_nick, destinatario)
                if "No hay regalos" in regalo:
                    c.privmsg(self.channel, regalo)
                else:
                    c.privmsg(self.channel, f"🎁 {sender_nick} le envió {regalo} a {destinatario}")
                    c.privmsg(self.channel, f"{destinatario}, usa !recibir o !rechazar")
            return

        elif msg == "!recibir":
            regalo_info = self.sistema_regalos.recibir_regalo(sender_nick)
            if regalo_info:
                c.privmsg(self.channel, f"🎉 {sender_nick} aceptó el regalo de {regalo_info['remitente']}: {regalo_info['regalo']}")
            else:
                c.privmsg(self.channel, f"{sender_nick}, no tienes regalos pendientes.")
            return

        elif msg == "!rechazar":
            if self.sistema_regalos.rechazar_regalo(sender_nick):
                c.privmsg(self.channel, f"❌ {sender_nick} rechazó el regalo.")
            else:
                c.privmsg(self.channel, f"{sender_nick}, no tienes regalos pendientes.")
            return

        # COMANDOS DE ENTRETENIMIENTO
        elif msg == ".chiste":
            if not self._chistes:
                c.privmsg(self.channel, "No hay chistes disponibles. Usa !agregar chiste <chiste>")
                return
            chiste = random.choice(self._chistes)
            c.privmsg(self.channel, chiste)
            return

        elif msg == ".chisme":
            if not self._chismes:
                c.privmsg(self.channel, "No hay chismes disponibles. Usa !agregar chisme <chiste>")
                return
            nicks_en_sala = list(self.channels[self.channel].users())
            if len(nicks_en_sala) >= 2:
                nick1, nick2 = random.sample(nicks_en_sala, 2)
                chisme = random.choice(self._chismes).replace("{nick1}", nick1).replace("{nick2}", nick2)
                c.privmsg(self.channel, chisme)
            else:
                c.privmsg(self.channel, "Necesito al menos 2 personas en la sala para chismear.")
            return

        elif msg.startswith(".destino final"):
            partes = full_msg.split()
            if len(partes) >= 3:
                nick = partes[2]
                destino = random.choice(self._destino_frases)
                c.privmsg(self.channel, f"{nick} {destino}")
            return

        elif msg.startswith(".amorometro"):
            partes = full_msg.split()
            if len(partes) >= 3:
                nick1 = partes[1]
                nick2 = partes[2]
                porcentaje = random.randint(0, 100)
                c.privmsg(self.channel, f"💖 El amor entre {nick1} y {nick2} es del {porcentaje}%")
            return

        elif msg.startswith(".odiometro"):
            partes = full_msg.split()
            if len(partes) >= 3:
                nick1 = partes[1]
                nick2 = partes[2]
                porcentaje = random.randint(0, 100)
                c.privmsg(self.channel, f"💔 El odio entre {nick1} y {nick2} es del {porcentaje}%")
            return

        elif msg.startswith(".sexometro"):
            partes = full_msg.split()
            if len(partes) >= 3:
                nick1 = partes[1]
                nick2 = partes[2]
                porcentaje = random.randint(0, 100)
                c.privmsg(self.channel, f"🔥 La química sexual entre {nick1} y {nick2} es del {porcentaje}%")
            return

        elif msg.startswith(".amistometro"):
            partes = full_msg.split()
            if len(partes) >= 3:
                nick1 = partes[1]
                nick2 = partes[2]
                porcentaje = random.randint(0, 100)
                c.privmsg(self.channel, f"🤝 La amistad entre {nick1} y {nick2} es del {porcentaje}%")
            return

        elif msg == ".quien me ama?":
            nicks_en_sala = list(self.channels[self.channel].users())
            if nicks_en_sala:
                amante = random.choice(nicks_en_sala)
                c.privmsg(self.channel, f"💕 {amante} te ama, {sender_nick}")
            return

        # COMANDOS DE AGREGAR CONTENIDO
        elif msg.startswith("!agregar juego extincion"):
            partes = full_msg.split("!agregar juego extincion", 1)
            if len(partes) >= 2 and partes[1].strip():
                nuevo_mensaje = partes[1].strip()
                self.juego_extincion.agregar_eliminacion(nuevo_mensaje)
                c.privmsg(sender_nick, f"✅ Extinción agregada: {nuevo_mensaje}")
                c.privmsg(self.channel, f"✅ {sender_nick} agregó una nueva forma de extinción")
            return

        elif msg.startswith("!agregar chiste"):
            partes = full_msg.split("!agregar chiste", 1)
            if len(partes) >= 2 and partes[1].strip():
                nuevo_chiste = partes[1].strip()
                self._chistes.append(nuevo_chiste)
                c.privmsg(sender_nick, f"✅ Chiste agregado: {nuevo_chiste}")
                c.privmsg(self.channel, f"✅ {sender_nick} agregó un nuevo chiste")
            return

        elif msg.startswith("!agregar chisme"):
            partes = full_msg.split("!agregar chisme", 1)
            if len(partes) >= 2 and partes[1].strip():
                nuevo_chisme = partes[1].strip()
                self._chismes.append(nuevo_chisme)
                c.privmsg(sender_nick, f"✅ Chisme agregado: {nuevo_chisme}")
                c.privmsg(self.channel, f"✅ {sender_nick} agregó un nuevo chisme")
            return

        elif msg.startswith("!agregar regalo"):
            partes = full_msg.split("!agregar regalo", 1)
            if len(partes) >= 2 and partes[1].strip():
                nuevo_regalo = partes[1].strip()
                self.sistema_regalos.agregar_regalo(nuevo_regalo)
                c.privmsg(sender_nick, f"✅ Regalo agregado: {nuevo_regalo}")
                c.privmsg(self.channel, f"✅ {sender_nick} agregó un nuevo regalo")
            return

        # JUEGO EXTINCION
        elif msg == "!empezarextincion":
            if self.juego_extincion.en_curso:
                c.privmsg(self.channel, "Ya hay una partida de Extinción en curso.")
                return
            self.juego_extincion.en_curso = True
            c.privmsg(self.channel, f"¡{sender_nick} ha iniciado una partida de Extinción! Usa '!unirseextincion' para unirte. Tienes 60 segundos.")
            self.juego_extincion.jugadores = [sender_nick]
            self.juego_extincion.temporizador = threading.Timer(60.0, self.verificar_jugadores_extincion, args=[c])
            self.juego_extincion.temporizador.start()
            return

        elif msg == "!unirseextincion":
            if not self.juego_extincion.en_curso:
                c.privmsg(self.channel, "No hay ninguna partida de Extinción en curso.")
                return
            if sender_nick in self.juego_extincion.jugadores:
                c.privmsg(self.channel, f"¡{sender_nick}, ya estás en la partida!")
                return
            self.juego_extincion.jugadores.append(sender_nick)
            c.privmsg(self.channel, f"{sender_nick} se ha unido a la partida. ¡Somos {len(self.juego_extincion.jugadores)}!")
            return

        elif msg == "!reiniciarextincion":
            self.juego_extincion.reiniciar()
            c.privmsg(self.channel, "El juego de 'Extinción' ha sido reiniciado.")
            return

    def verificar_jugadores_extincion(self, c):
        if len(self.juego_extincion.jugadores) < 2:
            c.privmsg(self.channel, "Se acabó el tiempo. El juego de Extinción necesita al menos 2 jugadores. Partida cancelada.")
            self.juego_extincion.reiniciar()
        else:
            self.juego_extincion.iniciar_extincion(c, self.channel)

    def mostrar_comandos_pv(self, c, nick):
        comandos = [
            "**COMANDOS DEL BOT:**",
            " **Entretenimiento:**",
            " .chiste - Cuenta un chiste",
            " .chisme - Chisme aleatorio",
            " .destino final <nick> - Predice destino",
            " .amorometro <nick1> <nick2> - % de amor",
            " .odiometro <nick1> <nick2> - % de odio",
            " .sexometro <nick1> <nick2> - % de sexo",
            " .amistometro <nick1> <nick2> - % de amistad",
            " .quien me ama? - Quién te ama",
            " **Sistema de Besos:**",
            " !besos1 <nick> - Beso suave",
            " !besos2 <nick> - Beso apasionado",
            " !besos3 <nick> - Beso francés",
            " !besos4 <nick> - Beso esquimal",
            " **Sistema de Regalos:**",
            " !regalo <nick> - Enviar regalo",
            " !recibir - Aceptar regalo",
            " !rechazar - Rechazar regalo",
            " **Juego Extinción:**",
            " !empezarextincion - Iniciar partida",
            " !unirseextincion - Unirse a partida",
            " !reiniciarextincion - Reiniciar juego",
            " !agregar juego extincion <texto> - Agregar extinción",
            " **Agregar Contenido:**",
            " !agregar chiste <texto> - Agregar chiste",
            " !agregar chisme <texto> - Agregar chisme",
            " !agregar regalo <texto> - Agregar regalo"
        ]
        for comando in comandos:
            c.privmsg(nick, comando)
        c.privmsg(self.channel, f"{nick}, te he enviado la lista de comandos por mensaje privado.")

def main():
    server = "irc.chateamos.org"
    port = 6667
    channel = "#persyvall"
    nickname = "corazon_tiffosy"
    password = "Josue1997"

    bot = BotIRC(channel, nickname, password, server, port)
    bot.start()

if __name__ == "__main__":
    main()
