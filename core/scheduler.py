import threading
import time

class Scheduler:
    def __init__(self):
        self.tasks = []
        self.running = False

    def add_task(self, interval, function):
        """Her interval saniyede bir fonksiyonu çalıştırır."""
        self.tasks.append((interval, function))

    def start(self):
        self.running = True
        threading.Thread(target=self.loop, daemon=True).start()

    def loop(self):
        last_run = [0] * len(self.tasks)

        while self.running:
            now = time.time()

            for i, (interval, func) in enumerate(self.tasks):
                if now - last_run[i] >= interval:
                    try:
                        func()
                    except Exception as e:
                        print("Scheduled task error:", e)
                    last_run[i] = now

            time.sleep(0.1)

    def stop(self):
        self.running = False
