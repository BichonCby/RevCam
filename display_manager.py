# display_manager.py
import threading
import time
from datetime import datetime

import tm1637


class DisplayManager:
    def __init__(self, clk_pin=23, dio_pin=24):
        self.display_lock = threading.Lock() # thread pour eviter les conflits d'acces au GPIO
        self.display = tm1637.TM1637("/dev/gpiochip0", clk=clk_pin, dio=dio_pin)
        self.brightness_val = 2
        with self.display_lock:
            self.display.brightness(self.brightness_val)
        self.running = False
        self.mode = 'init'
        self.texte = "8888"
        self.colon = True
        self.text_prev = None
        
    def show_time(self):
        """Affiche l'heure courante"""
        now = datetime.now()
        hours = now.hour
        minutes = now.minute
        self.texte = f"{hours:02d}{minutes:02d}"
        self.colon = now.second % 2 == 0
        with self.display_lock:
            self.display.numbers(hours, minutes, self.colon)
    
    def set_mode(self,mode):
        self.mode = mode
        
    def set_text(self,text):
        if text == self.text_prev:
            return
        self.text_prev = text
        print(f"ecriture texte {text}")
        if len(text) > 4:
            text = text[:4]
        self.texte = text
        self.colon = False
        
        self._show_message(self.texte)
        
    def _show_message(self, text):
        """Affiche un message temporaire"""
        if len(text) > 4:
            text = text[:4]
        with self.display_lock:
            self.display.show(text)
    
    def get_display(self):
        return self.texte,self.colon
        
    def set_brightness(self, brightness):
        """Règle la luminosité (0-7)"""
        brightness_sat = max(1, min(7, brightness))
        with self.display_lock:
            if brightness_sat == self.brightness_val:
                return
            self.brightness_val = brightness_sat
            self.display.brightness(self.brightness_val)
    
    def run(self):
        """Boucle principale d'affichage"""
        self.running = True
        last_second = -1
        
        while self.running:
            if self.mode == 0:
                now = datetime.now()
                if now.second != last_second:
                    self.show_time()
                    last_second = now.second
            else:
                self.set_text(self.texte)
            time.sleep(0.1)
    
    def stop(self):
        """Arrête l'affichage"""
        self.running = False
        self.set_text("    ")#---- serait mieux TODO