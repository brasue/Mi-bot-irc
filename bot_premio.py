import irc.bot
import time
import threading

class PremioBot(irc.bot.SingleServerIRCBot):
    def __init__(self, channel, nickname, server, password, port=6667):
        irc.bot.SingleServerIRCBot.__init__(self, [(server, port, password)], nickname, nickname)
        self.channel = channel
        self.last_premio_time = 0

    def on_welcome(self, c, e):
        c.join(self.channel)
        print(f"persyvall se unió al canal: {self.channel}")

        worker_thread = threading.Thread(target=self.do_work)
        worker_thread.daemon = True
        worker_thread.start()

    def do_work(self):
        while True:
            now = time.time()
            connection = self.connection

            # Enviar .premio cada 14 segundos
            if now - self.last_premio_time >= 14:
                connection.privmsg(self.channel, ".premio")
                self.last_premio_time = now
                print(f"[{time.ctime()}] persyvall envió: .premio")

            time.sleep(1)

def main():
    server = "irc.chateamos.org"
    channel = "#ws_juegos"
    nickname = "persyvall"
    password = "123456789012"

    bot = PremioBot(channel, nickname, server, password)
    bot.start()

if __name__ == "__main__":
    main()
