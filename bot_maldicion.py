import irc.bot
import time
import threading

class MaldicionBot(irc.bot.SingleServerIRCBot):
    def __init__(self, channel, nickname, server, password, port=6667):
        irc.bot.SingleServerIRCBot.__init__(self, [(server, port, password)], nickname, nickname)
        self.channel = channel
        self.last_maldicion_time = 0

    def on_welcome(self, c, e):
        c.join(self.channel)
        print(f"^CAMA^ se unió al canal: {self.channel}")

        worker_thread = threading.Thread(target=self.do_work)
        worker_thread.daemon = True
        worker_thread.start()

    def do_work(self):
        while True:
            now = time.time()
            connection = self.connection

            # Enviar .maldicion persyvall borrar cada 2 minutos (120 segundos)
            if now - self.last_maldicion_time >= 120:
                connection.privmsg(self.channel, ".maldicion persyvall borrar")
                self.last_maldicion_time = now
                print(f"[{time.ctime()}] ^CAMA^ envió: .maldicion persyvall borrar")

            time.sleep(1)

def main():
    server = "irc.chateamos.org"
    channel = "#ws_juegos"
    nickname = "^CAMA^"
    password = "PersyvallB*$"

    bot = MaldicionBot(channel, nickname, server, password)
    bot.start()

if __name__ == "__main__":
    main()
