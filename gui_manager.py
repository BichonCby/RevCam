# gui_manager.py - Version complète corrigée
import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from config import config

class TM1637DisplayWidget(QWidget):
    """Widget qui simule l'affichage du TM1637"""
    
    # Segments pour les chiffres (7 segments)
    #  ---0---
    #  |     |
    #  5     1
    #  |     |
    #  ---7---
    #  |     |
    #  4     2
    #  |     |
    #  ---3---
    
    SEGMENT_MAP = {
        '0': [1,1,1,1,1,1,0],
        '1': [0,1,1,0,0,0,0],
        '2': [1,1,0,1,1,0,1],
        '3': [1,1,1,1,0,0,1],
        '4': [0,1,1,0,0,1,1],
        '5': [1,0,1,1,0,1,1],
        '6': [1,0,1,1,1,1,1],
        '7': [1,1,1,0,0,0,0],
        '8': [1,1,1,1,1,1,1],
        '9': [1,1,1,1,0,1,1],
        'A': [1,1,1,0,1,1,1],
        'b': [0,0,1,1,1,1,1],
        'C': [1,0,0,1,1,1,0],
        'c': [0,0,0,1,1,0,1],
        'd': [0,1,1,1,1,0,1],
        'E': [1,0,0,1,1,1,1],
        'F': [1,0,0,0,1,1,1],
        'H': [0,1,1,0,1,1,1],
        'L': [0,0,0,1,1,1,0],
        'P': [1,1,0,0,1,1,1],
        'r': [0,0,0,0,1,0,1],
        'U': [0,1,1,1,1,1,0],
        '-': [0,0,0,0,0,0,1],
        '_': [0,0,0,0,0,1,0],
        ' ': [0,0,0,0,0,0,0],
        'o': [0,0,1,1,1,0,1],
        'O': [1,1,1,1,1,1,0],
        'l': [0,0,0,0,1,1,0],
        'L': [0,0,0,1,1,1,0],
        'Y': [0,1,1,1,0,1,1],
        'n': [0,0,1,0,1,0,1]
    }
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(240, 70)
        self.setMaximumSize(400, 120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        # Valeurs d'affichage
        self.digits = ['8', '8', '8', '8']
        self.colon = True
        self.brightness = 5
        
        # Fond noir pour simuler l'afficheur
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(10, 10, 10))
        self.setPalette(palette)
        
        # Police pour le label texte (optionnel)
        self.text_label = QLabel(self)
        self.text_label.setStyleSheet("color: #00ff00; font-family: monospace; font-size: 12px; background-color: transparent;")
        self.text_label.setAlignment(Qt.AlignCenter)
        self.text_label.setGeometry(0, 55, 200, 20)
    
    def resizeEvent(self, event):
        """Ajuste la position du label quand le widget est redimensionné"""
        #super().resizeEvent(event)
        #self.text_label.setGeometry(0, self.height() - 18, self.width(), 15)
        
    def set_display(self, text, colon=True):
        """Affiche un texte de 4 caractères"""
        #text = str(text).upper()
        # Remplir avec des espaces
        self.digits = list(text.ljust(4)[:4])
        self.colon = colon
        self.update()
    
    def set_numbers(self, num1, num2, colon=True):
        """Affiche deux nombres (format HH:MM)"""
        text = f"{num1:02d}{num2:02d}"
        self.set_display(text, colon)
    
    def clear(self):
        """Efface l'affichage"""
        self.digits = [' ', ' ', ' ', ' ']
        self.update()
    
    def set_brightness(self, value):
        """Simule la luminosité (0-7)"""
        self.brightness = max(0, min(7, value))
        self.update()
    
    def paintEvent(self, event):
        """Dessine l'afficheur 7 segments"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Calculer la taille de chaque digit
        w = self.width()
        h = self.height()
                
        # CORRECTION : Calculer une marge proportionnelle
        margin = max(10, w // 20)
        available_width = w - (2 * margin)
        
        # CORRECTION : Espace pour les deux-points
        colon_width = 8
        digit_total_width = available_width - colon_width
        digit_width = digit_total_width // 4
        digit_height = h - 25  # Réserver de la place pour le label
        
        # Ne pas dépasser une taille raisonnable
        digit_width = min(digit_width, 45)
        digit_height = min(digit_height, 65)
        
        # Recalculer la position de départ pour centrer
        total_digits_width = (digit_width * 4) + colon_width
        start_x = (w - total_digits_width) // 2
        
        # Couleurs
        intensity = 30 + (self.brightness * 20)  # 30 à 170
        color_on = QColor(0, intensity, 0)
        color_off = QColor(0, 15, 0)
        
        # Dessiner les 4 digits
        for i, digit in enumerate(self.digits):
            x = 20 + i * digit_width + (i * 5)  # 5px d'espace entre digits
            if i >= 2:# and self.colon:
                x += 8  # Décalage pour les deux-points
            
            self.draw_digit(painter, x, 10, digit_width, digit_height, digit, color_on, color_off)
        
        # Dessiner les deux-points
        if self.colon:
            colon_x = 20 + 2 * digit_width + 10
            colon_y1 = h // 2 - 8
            colon_y2 = h // 2 + 8
            
            painter.setBrush(color_on)
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(colon_x, colon_y1, 4, 4)
            painter.drawEllipse(colon_x, colon_y2, 4, 4)
        else:
            colon_x = 20 + 2 * digit_width + 10
            colon_y1 = h // 2 - 8
            colon_y2 = h // 2 + 8
            
            painter.setBrush(color_off)
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(colon_x, colon_y1, 4, 4)
            painter.drawEllipse(colon_x, colon_y2, 4, 4)
        # Afficher l'état en bas
        if self.brightness < 7:
            self.text_label.setText(f"Brightness: {self.brightness}/7")
        else:
            self.text_label.setText("")
    
    def draw_digit(self, painter, x, y, w, h, digit, color_on, color_off):
        """Dessine un chiffre 7 segments"""
        segments = self.SEGMENT_MAP.get(digit, [0,0,0,0,0,0,0])
        
        # Épaisseur des segments
        thick = max(3, w // 8)
        margin = thick // 2
        
         # Segment A (haut)
        painter.setBrush(color_on if segments[0] else color_off)
        painter.setPen(Qt.NoPen)
        painter.drawRect(x + margin, y, w - 2*margin, thick)
        
        # Segment B (haut droit)
        painter.setBrush(color_on if segments[1] else color_off)
        painter.drawRect(x + w - thick, y + margin, thick, (h//2) - margin)
        
        # Segment C (bas droit)
        painter.setBrush(color_on if segments[2] else color_off)
        painter.drawRect(x + w - thick, y + h//2 + margin, thick, (h//2) - margin)
        
        # Segment D (bas)
        painter.setBrush(color_on if segments[3] else color_off)
        painter.drawRect(x + margin, y + h - thick, w - 2*margin, thick)
        
        # Segment E (bas gauche)
        painter.setBrush(color_on if segments[4] else color_off)
        painter.drawRect(x, y + h//2 + margin, thick, (h//2) - margin)
        
        # Segment F (haut gauche)
        painter.setBrush(color_on if segments[5] else color_off)
        painter.drawRect(x, y + margin, thick, (h//2) - margin)
        
        # Segment G (milieu)
        painter.setBrush(color_on if segments[6] else color_off)
        painter.drawRect(x + margin, y + h//2 - thick//2, w - 2*margin, thick)


class VideoThread(QThread):
    change_pixmap_signal = pyqtSignal(np.ndarray, str)
    change_luminosity_signal = pyqtSignal(int)
    
    def __init__(self, camera_manager):
        super().__init__()
        self.camera_manager = camera_manager
        self.mode = "nopic"
        self.running = True
    
    def set_mode(self, mode):
        self.mode = mode
    
    def run(self):
        last_luminosity = None
        black_frame_prev = False
        while self.running:
            
            frame = None
            try:
                #print(f"mode video = {self.mode} luminosity = {self.camera_manager.luminosity}")
                if self.mode == "raw":
                    frame = self.camera_manager.current_frame_raw
                elif self.mode == "bw":
                    if self.camera_manager.current_frame_bw is not None:
                        frame = cv2.cvtColor(
                            self.camera_manager.current_frame_bw, 
                            cv2.COLOR_GRAY2RGB
                        )
                elif self.mode == "motion":
                    frame = cv2.cvtColor(
                        self.camera_manager.current_frame_detection,
                        cv2.COLOR_GRAY2RGB
                        )
                elif self.mode == "nopic":
                    frame = np.zeros((800,600,3),dtype=np.uint8)
                    #frame = self.camera_manager.current_frame_motion
                
                if frame is not None:
                    if self.mode != "nopic" or not black_frame_prev:
                        self.change_pixmap_signal.emit(frame, self.mode)
                    luminosity = self.camera_manager.luminosity
                    if luminosity != last_luminosity:
                        print(f"MAJ lum {luminosity} last {last_luminosity}")
                        self.change_luminosity_signal.emit(luminosity)
                        last_luminosity = luminosity
                black_frame_prev = self.mode == "nopic"
            except Exception as e:
                print(f"Erreur dans VideoThread: {e}")
            
            self.msleep(100)
    
    def stop(self):
        self.running = False
        self.wait()

class GUIManager(QMainWindow):
    BOUTON_PLUS = 1
    BOUTON_MOINS = 0
    BOUTON_SNOOZE = 2
    BOUTON_MODE = 3
    BOUTON_LOVE = 4
    
    counter_update_signal = pyqtSignal(int)
    status_update_signal = pyqtSignal(str, str, str)  # (text, style_sheet)
    led_update_signal = pyqtSignal(bool, bool,bool)
    
    def __init__(self, camera_manager, display_manager, audio_manager, gpio_controller, playlist_manager):
        super().__init__()
        self.camera_manager = camera_manager
        self.display_manager = display_manager
        self.audio_manager = audio_manager
        self.gpio_controller = gpio_controller
        self.playlist_manager = playlist_manager
        
        self.setWindowTitle("Système de Surveillance - Raspberry Pi")
        self.setGeometry(100, 100, 1200, 800)
        
        self.slider_multipliers = {}
        
        self.init_ui()
        
        self.video_thread = VideoThread(camera_manager)
        self.video_thread.change_pixmap_signal.connect(self.update_image)
        self.video_thread.change_luminosity_signal.connect(self.update_luminosity)
        self.video_thread.start()

        # Timer pour synchroniser l'affichage TM1637 simulé
        self.tm1637_timer = QTimer()
        self.tm1637_timer.timeout.connect(self.update_tm1637_display)
        self.tm1637_timer.start(500)  # Mise à jour 2x par seconde    
        
        # etat des Led
        self.led1 = False
        self.led2 = False
        self.led3 = False

        # les boutons ont les memes numero que sur le GPIO
        self.pin_btn_volume_up = config.get("GPIO", "PIN_BTN_VOLUME_UP")
        self.pin_btn_volume_down = config.get("GPIO", "PIN_BTN_VOLUME_DOWN")
        self.pin_btn_alarm_set = config.get("GPIO", "PIN_BTN_ALARM_SET")
        self.pin_btn_mode = config.get("GPIO", "PIN_BTN_MODE")
        self.pin_btn_love = config.get("GPIO", "PIN_BTN_LOVE")
        
        #gestion de l'affichage du compteur
        self.counter_update_signal.connect(self.update_counter_display)
        # Configurez un timer dans l'interface pour demander le compteur
        self.counter_timer = QTimer()
        self.counter_timer.timeout.connect(self.request_counter_update)
        self.counter_timer.start(200)  # Mise à jour toutes les 200 ms
        
        self.status_update_signal.connect(self.update_status)
        self.led_update_signal.connect(self.set_led)
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QHBoxLayout(central_widget)
        
        # Panneau gauche - Vidéo
        left_panel = QWidget()
        left_panel.setMaximumWidth(550)
        left_layout = QVBoxLayout(left_panel)
        
        self.video_label = QLabel()
        self.video_label.setMinimumSize(480, 360)
        self.video_label.setMaximumSize(480, 360)
        self.video_label.setStyleSheet("border: 2px solid black; background-color: #333;")
        self.video_label.setScaledContents(True)
        left_layout.addWidget(self.video_label)
        
        # Boutons de mode vidéo
        mode_layout = QHBoxLayout()
        self.btn_raw = QPushButton("RAW")
        self.btn_bw = QPushButton("Noir & Blanc")
        self.btn_motion = QPushButton("Détection")
        self.btn_nopic = QPushButton("Black screen")
        self.btn_nopic.setStyleSheet("font-weight: bold;")
        
        self.btn_raw.clicked.connect(lambda: self.set_video_mode("raw"))
        self.btn_bw.clicked.connect(lambda: self.set_video_mode("bw"))
        self.btn_motion.clicked.connect(lambda: self.set_video_mode("motion"))
        self.btn_nopic.clicked.connect(lambda: self.set_video_mode("nopic"))
        
        mode_layout.addWidget(self.btn_raw)
        mode_layout.addWidget(self.btn_bw)
        mode_layout.addWidget(self.btn_motion)
        mode_layout.addWidget(self.btn_nopic)
        left_layout.addLayout(mode_layout)
        
        # Bouton d'activation de la camera
        cam_ON_layout = QHBoxLayout()
        self.cam_ON_label = QLabel("Activation camera")
        self.btn_cam_ON = QPushButton("ON")
        self.btn_cam_ON.setFixedWidth(100)
        cam_ON_layout.addWidget(self.cam_ON_label)
        cam_ON_layout.addWidget(self.btn_cam_ON)
        self.btn_cam_ON.clicked.connect(self.set_cam_active)
        if self.camera_manager.camera_is_ON:
            self.btn_cam_ON.setText("ON ")
            self.btn_cam_ON.setStyleSheet("QPushButton {background-color: green;color: black;border-radius: 5px;}")
        else: #On allume
            self.btn_cam_ON.setText("OFF")
            self.btn_cam_ON.setStyleSheet("QPushButton {background-color: black;color: white;border-radius: 5px;}")
        left_layout.addLayout(cam_ON_layout)
        
        
        # affichage de la luminosite camera
        
        lumin_layout =QHBoxLayout()
        self.lumin_label = QLabel("Luminosité camera :")
        self.lumin_value = QLabel("49")
        self.lumin_visu = QLabel("█")
        lumin_layout.addWidget(self.lumin_label)
        lumin_layout.addWidget(self.lumin_value)
        lumin_layout.addWidget(self.lumin_visu)
        left_layout.addLayout(lumin_layout)
        
        # NOUVEAU : Widget d'affichage TM1637 simulé
        tm1637_container = QGroupBox("État de l'afficheur TM1637")
        tm1637_container.setStyleSheet("QGroupBox { font-weight: bold; }")
        tm1637_container.setMinimumHeight(120)  # Hauteur minimale
        tm1637_container.setMaximumHeight(150)  # Hauteur maximale  
        
        container_layout = QVBoxLayout(tm1637_container)
        container_layout.setContentsMargins(5, 10, 5, 5)  # Marges réduites
        container_layout.setSpacing(2)
        
        self.tm1637_sim = TM1637DisplayWidget()
        container_layout.addWidget(self.tm1637_sim, 0, Qt.AlignCenter)
        
        # Label pour l'info texte
        #self.tm1637_info = QLabel("Affichage synchronisé avec l'afficheur physique")
        #self.tm1637_info.setStyleSheet("color: gray; font-size: 10px;")
        #self.tm1637_info.setAlignment(Qt.AlignCenter)
        #container_layout.addWidget(self.tm1637_info)
        
        left_layout.addWidget(tm1637_container)
        
        # Panneau droit - Contrôles
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Section Caméra
        camera_group = QGroupBox("Paramètres Caméra")
        camera_layout = QFormLayout()
        
        
        self.resolution_slider = self.create_slider(0, 4, config.get("camera", "resolution"))
        self.resolution_slider.valueChanged.connect(self.update_resolution)
        camera_layout.addRow("Résolution:", self.resolution_slider)
        self.resolution_status = QLabel(self.get_resolution_label(config.get("camera", "resolution")))
        camera_layout.addRow("Résolution:", self.resolution_status)
        
#        camera_group.addWidget(self.resolution_status)        
        camera_group.setLayout(camera_layout)
        right_layout.addWidget(camera_group)
        
        #Section mouvement et enregistrement
        motion_record_layout = QHBoxLayout()
        # Section Mouvement
        motion_group = QGroupBox("Détection Mouvement")
        motion_layout = QFormLayout()
        
        self.threshold_spin = QSpinBox()
        self.threshold_spin.setRange(1, 100)
        self.threshold_spin.setValue(config.get("motion", "threshold"))
        self.threshold_spin.setFixedSize(100,30)
        self.threshold_spin.valueChanged.connect(self.update_threshold)
        motion_layout.addRow("Sensibilité:", self.threshold_spin)
 
        self.area_spin = QSpinBox()
        self.area_spin.setRange(1, 100)
        self.area_spin.setValue(config.get("motion", "min_area"))
        self.area_spin.setFixedSize(100,30)
        self.area_spin.valueChanged.connect(self.update_area)
        motion_layout.addRow("Nb points detection:", self.area_spin)
        
        self.blur_spin = QSpinBox()
        self.blur_spin.setRange(1, 100)
        self.blur_spin.setSingleStep(2)
        self.blur_spin.setValue(config.get("motion", "blur_size"))
        self.blur_spin.setFixedSize(100,30)
        self.blur_spin.valueChanged.connect(self.update_blur)
        motion_layout.addRow("Taille de flou:", self.blur_spin)
        
        motion_group.setLayout(motion_layout)
        motion_record_layout.addWidget(motion_group)

        # Section Enregistrement
        record_group = QGroupBox("Enregistrement")
        record_layout = QFormLayout()
        
        self.start_threshold_spin = QSpinBox()
        self.start_threshold_spin.setRange(1, 100)
        self.start_threshold_spin.setValue(config.get("record", "start_threshold"))
        self.start_threshold_spin.setFixedSize(100,30)
        self.start_threshold_spin.valueChanged.connect(self.update_start_threshold)
        record_layout.addRow("Seuil rec (0.1s):", self.start_threshold_spin)
 
        self.stop_threshold_spin = QSpinBox()
        self.stop_threshold_spin.setRange(1, 100)
        self.stop_threshold_spin.setValue(config.get("record", "stop_threshold"))
        self.stop_threshold_spin.setFixedSize(100,30)
        self.stop_threshold_spin.valueChanged.connect(self.update_stop_threshold)
        record_layout.addRow("seuil stop rec:", self.stop_threshold_spin)
        
        self.max_counter_spin = QSpinBox()
        self.max_counter_spin.setRange(1, 100)
        self.max_counter_spin.setValue(config.get("record", "max_counter"))
        self.max_counter_spin.setFixedSize(100,30)
        self.max_counter_spin.valueChanged.connect(self.update_max_counter)
        record_layout.addRow("Max compteur:", self.max_counter_spin)
        
        record_group.setLayout(record_layout)
        motion_record_layout.addWidget(record_group)
        right_layout.addLayout(motion_record_layout)
        # Section Audio
        audio_group = QGroupBox("Audio")
        audio_layout = QFormLayout()
        
        self.volume_slider = self.create_slider(0, 100, self.audio_manager.volume * 100)
        self.volume_slider.valueChanged.connect(self.update_volume)
        audio_layout.addRow("Volume:", self.volume_slider)
        
#        self.motion_sound_cb = QCheckBox()
#        self.motion_sound_cb.setChecked(config.get("audio", "play_on_motion"))
#        self.motion_sound_cb.stateChanged.connect(self.update_motion_sound)
#        audio_layout.addRow("Son sur mouvement:", self.motion_sound_cb)
        
        audio_group.setLayout(audio_layout)
        right_layout.addWidget(audio_group)
        
        # Section Affichage TM1637
        #display_group = QGroupBox("Affichage TM1637")
        #display_layout = QFormLayout()
        
        #self.display_brightness = self.create_slider(0, 7, config.get("display", "brightness_tm1637"))
        #self.display_brightness.valueChanged.connect(self.update_display_brightness)
        #display_layout.addRow("Luminosité:", self.display_brightness)
        
        #display_group.setLayout(display_layout)
        #right_layout.addWidget(display_group)
        
        # Boutons musique
        music_group = QGroupBox("Musique")
        music_layout = QHBoxLayout()
        
        self.btn_play = QPushButton("▶ Jouer")
        self.btn_stop = QPushButton("⏹ Arrêter")
        self.btn_playlist = QPushButton("▶ Playlist")
        self.btn_stop_playlist = QPushButton("⏹ Stop")
        self.btn_next = QPushButton("⏭ Suivant")

        self.btn_play.clicked.connect(self.play_music)
        self.btn_stop.clicked.connect(self.stop_music)
        self.btn_playlist.clicked.connect(self.play_playlist)
        self.btn_stop_playlist.clicked.connect(self.stop_playlist)
        self.btn_next.clicked.connect(self.next_song)
        
        music_layout.addWidget(self.btn_play)
        music_layout.addWidget(self.btn_stop)
        music_layout.addWidget(self.btn_playlist)
        music_layout.addWidget(self.btn_stop_playlist)
        music_layout.addWidget(self.btn_next)
        
        music_group.setLayout(music_layout)
        right_layout.addWidget(music_group)
        
        # Statut
        status_group = QGroupBox("Statut")
        status_layout = QVBoxLayout()
        self.record_status = QLabel("Pas d enregistrement")
        self.motion_status = QLabel("🟢 Aucun mouvement")
        self.motion_counter = QLabel("Compteur 0")
        status_layout.addWidget(self.motion_status)
        status_layout.addWidget(self.record_status)
        status_layout.addWidget(self.motion_counter)
        status_group.setLayout(status_layout)
        right_layout.addWidget(status_group)
        
        # Boutons et LED
        btnled_group = QGroupBox("LED et boutons")
        btnled_layout = QHBoxLayout()
        self.btn_plus = QPushButton("PLUS")
        self.btn_moins = QPushButton("MOINS")
        self.btn_snooze = QPushButton("snooze")
        self.btn_mode = QPushButton("mode")
        self.btn_love = QPushButton("❤️")
        self.greenled_label = QLabel()
        self.redled_label = QLabel()
        self.greenled_label.setFixedSize(20, 20)
        self.greenled_label.setStyleSheet("""
                background-color: #000000;
                border-radius: 10px;
                border: 2px solid #00AA00;
            """)
        self.redled_label.setFixedSize(20, 20)
        self.redled_label.setStyleSheet("""
                background-color: #000000;
                border-radius: 10px;
                border: 2px solid #00AA00;
            """)
        btnled_layout.addWidget(self.btn_plus)
        btnled_layout.addWidget(self.btn_moins)
        btnled_layout.addWidget(self.btn_snooze)
        btnled_layout.addWidget(self.btn_mode)
        btnled_layout.addWidget(self.btn_love)
        btnled_layout.addWidget(self.greenled_label)
        btnled_layout.addWidget(self.redled_label)
        btnled_group.setLayout(btnled_layout)
        self.btn_plus.pressed.connect(self.button_plus)
        self.btn_moins.pressed.connect(self.button_moins)
        self.btn_snooze.pressed.connect(self.button_snooze)
        self.btn_mode.pressed.connect(self.button_mode)
        self.btn_love.pressed.connect(self.button_love)
        self.btn_plus.released.connect(self.button_plus_released)
        self.btn_moins.released.connect(self.button_moins_released)
        self.btn_snooze.released.connect(self.button_snooze_released)
        self.btn_mode.released.connect(self.button_mode_released)
        self.btn_love.released.connect(self.button_love_released)
        right_layout.addWidget(btnled_group)
        
        right_layout.addStretch()
        
        layout.addWidget(left_panel, 1)
        layout.addWidget(right_panel, 1)

    def update_status(self, target, text, style_sheet):
        """Méthode exécutée dans le thread principal pour mettre à jour le statut."""
        if target == "record":
            self.record_status.setText(text)
            self.record_status.setStyleSheet(style_sheet)
        
        elif target == "motion":
            self.motion_status.setText(text)
            self.motion_status.setStyleSheet(style_sheet)
        else:
            print(f"Error guimanager update status uncorrect target {target}")
        
    def request_counter_update(self):
        """Demande la valeur du compteur au thread CameraManager"""
        # Utilisez la méthode sécurisée pour lire le compteur depuis un autre thread
        if hasattr(self.camera_manager, 'get_motion_counter'):
            counter_value = self.camera_manager.get_motion_counter()
            self.counter_update_signal.emit(counter_value)

    def update_counter_display(self, value):
        """Met à jour l'affichage du compteur (exécuté dans le thread GUI)"""
        # Mettez à jour votre label ici
        self.motion_counter.setText(f"Compteur: {value}")
        #pass # Adaptez avec votre code d'affichage
        
    def update_tm1637_display(self):
        """Met à jour l'affichage simulé depuis le vrai TM1637"""
        #appele toutes les 500ms
        try:
            # Récupérer l'état réel depuis le display_manager
            # Pour cela, vous devez stocker les dernières valeurs dans display_manager
            # Ou simplement lire l'heure actuelle (comportement identique)
            #from datetime import datetime
            #now = datetime.now()
            texte,colon = self.display_manager.get_display()
            #self.tm1637_sim.set_numbers(now.hour, now.minute, colon=(now.second % 2 == 0))
            self.tm1637_sim.set_display(texte,colon)
            #################
            # Synchroniser la luminosité
            if hasattr(self.display_manager, 'brightness_val'):
                self.tm1637_sim.set_brightness(self.display_manager.brightness_val)
        except Exception as e:
            print(f"Erreur synchro TM1637: {e}")
        
    def create_slider(self, min_val, max_val, initial):
        """Crée un slider avec gestion des floats"""
        slider = QSlider(Qt.Horizontal)
        
        if isinstance(min_val, float) or isinstance(max_val, float) or isinstance(initial, float):
            multiplier = 100
            slider.setMinimum(int(min_val * multiplier))
            slider.setMaximum(int(max_val * multiplier))
            slider.setValue(int(initial * multiplier))
            self.slider_multipliers[slider] = multiplier
        else:
            slider.setMinimum(int(min_val))
            slider.setMaximum(int(max_val))
            slider.setValue(int(initial))
            self.slider_multipliers[slider] = 1
        
        slider.setTickPosition(QSlider.TicksBelow)
        return slider
    
    def set_cam_active(self):
        if self.camera_manager.camera_is_ON:#on eteint
            self.camera_manager.activate_camera(False)
            self.btn_cam_ON.setText("OFF")
            self.btn_cam_ON.setStyleSheet("QPushButton {background-color: black;color: white;border-radius: 5px;}")
        else: #On allume
            self.camera_manager.activate_camera(True)
            self.btn_cam_ON.setText("ON ")
            self.btn_cam_ON.setStyleSheet("QPushButton {background-color: green;color: black;border-radius: 5px;}")
        config.set("camera", "active", self.camera_manager.camera_is_ON)
        print(f"activite camera {self.camera_manager.camera_is_ON}")
        
    def get_slider_value(self, slider):
        """Récupère la valeur réelle d'un slider"""
        multiplier = self.slider_multipliers.get(slider, 1)
        return slider.value() / multiplier
    
    def set_video_mode(self, mode):
        self.video_thread.set_mode(mode)
        self.btn_raw.setStyleSheet("font-weight: normal;")
        self.btn_bw.setStyleSheet("font-weight: normal;")
        self.btn_motion.setStyleSheet("font-weight: normal;")
        self.btn_nopic.setStyleSheet("font-weight: normal;")
        
        if mode == "raw":
            self.btn_raw.setStyleSheet("font-weight: bold;")
        elif mode == "bw":
            self.btn_bw.setStyleSheet("font-weight: bold;")
        elif mode == "motion":
            self.btn_motion.setStyleSheet("font-weight: bold;")
        elif mode == "nopic":
            self.btn_nopic.setStyleSheet("font-weight: bold;")
    
    def update_image(self, frame, mode):
        """Met à jour l'affichage vidéo"""
        try:
            if len(frame.shape)==3:
                h, w, ch = frame.shape
            else:
                h, w = frame.shape
                ch = 1
            bytes_per_line = ch * w
            qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.video_label.size()/2, 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            self.video_label.setPixmap(scaled_pixmap)
           # QApplication.processEvents() ChatGPT
        except Exception as e:
            print(f"Erreur affichage: {e}")
            
    def update_luminosity(self,value):
        #met a jour la luminosite sur l'IHM
        
        self.lumin_value.setText(f"{value}")
        self.lumin_visu.setStyleSheet(f"color: rgb({value}, {value},{value});") 
        # et pour le display
        if value >= 200:
            self.display_manager.set_brightness(7)
        elif value > 180:
            self.display_manager.set_brightness(6)
        elif value > 120:
            self.display_manager.set_brightness(5)
        elif value > 100:
            self.display_manager.set_brightness(4)
        elif value > 80:
            self.display_manager.set_brightness(3)
        elif value > 50:
            self.display_manager.set_brightness(2)
        elif value > 20:
            self.display_manager.set_brightness(1)
        else:
            self.display_manager.set_brightness(0)
        
    def update_resolution(self):
        value = int(self.get_slider_value(self.resolution_slider))
        config.set("camera", "resolution", value)
        self.camera_manager.update_camera_params()
    
    def update_threshold(self):
        value = int(self.get_slider_value(self.threshold_spin))
        config.set("motion", "threshold", value)
        self.camera_manager.motion_threshold = value
    
    def update_area(self, value):
        config.set("motion", "min_area", value)
        self.camera_manager.min_motion_area = value

    def update_blur(self, value):
        config.set("motion", "blur_size", value)
        self.camera_manager.blur_size = value

    def update_start_threshold(self, value):
        config.set("record", "start_threshold", value)
        self.camera_manager.start_threshold = value

    def update_stop_threshold(self, value):
        config.set("record", "stop_threshold", value)
        self.camera_manager.stop_threshold = value

    def update_max_counter(self, value):
        config.set("record", "max_counter", value)
        self.camera_manager.max_counter = value
    
    def update_volume(self):
        value = self.get_slider_value(self.volume_slider)
        self.audio_manager.set_volume(value / 100)
        config.set("audio", "volume", value / 100)
    
#    def update_motion_sound(self, state):
#        config.set("audio", "play_on_motion", state == Qt.Checked)
    
    #def update_display_brightness(self):
    #    value = int(self.get_slider_value(self.display_brightness))
    #    config.set("display", "brightness_tm1637", value)
    #    self.display_manager.set_brightness(value)

    def play_music(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Choisir un fichier audio", "music/", 
            "Audio Files (*.mp3 *.wav *.ogg)"
        )
        if filepath:
            self.audio_manager.play_music(filepath)
    
    def stop_music(self):
        self.audio_manager.stop_music()
    
    def button_plus(self):
        self.gpio_controller.push_button(self.pin_btn_volume_up,True)
        print("bouton plus")
 
    def button_moins(self):
        self.gpio_controller.push_button(self.pin_btn_volume_down,True)
        print("bouton moins")

    def button_snooze(self):
        self.gpio_controller.push_button(self.pin_btn_alarm_set,True)
        print("bouton snooze")

    def button_mode(self):
        self.gpio_controller.push_button(self.pin_btn_mode,True)
        print("bouton mode")

    def button_love(self):
        self.gpio_controller.push_button(self.pin_btn_love,True)
        print("bouton love appui")

    def button_plus_released(self):
        self.gpio_controller.push_button(self.pin_btn_volume_up,False)
        print("bouton plus")
 
    def button_moins_released(self):
        self.gpio_controller.push_button(self.pin_btn_volume_down,False)
        print("bouton moins")

    def button_snooze_released(self):
        self.gpio_controller.push_button(self.pin_btn_alarm_set,False)
        print("bouton snooze")

    def button_mode_released(self):
        self.gpio_controller.push_button(self.pin_btn_mode,False)
        print("bouton mode")

    def button_love_released(self):
        self.gpio_controller.push_button(self.pin_btn_love,False)
        print("bouton love relache")

    def play_playlist(self):
        self.playlist_manager.start()

    def stop_playlist(self):
        self.playlist_manager.stop()

    def next_song(self):
        self.playlist_manager.skip()
        
    def set_led(self,led1,led2,led3):
        #print(f"led callback appele {led1} {led2}")
        if led1 and not self.led1:
            #self.greenled_label.setText("🟢green")
            self.led1 = True
            self.greenled_label.setStyleSheet("""
                background-color: #00FF00;
                border-radius: 10px;
                border: 2px solid #00AA00;
            """)
        elif not led1 and self.led1:
            self.led1 = False
            self.greenled_label.setStyleSheet("""
                background-color: #000000;
                border-radius: 10px;
                border: 2px solid #00AA00;
            """)
        if led2 and not self.led2:
            self.led2 = True
            self.redled_label.setStyleSheet("""
                background-color: #FF0000;
                border-radius: 10px;
                border: 2px solid #00AA00;
            """)
        elif not led2 and self.led2:
            self.led2 = False
            self.redled_label.setStyleSheet("""
                background-color: #000000;
                border-radius: 10px;
                border: 2px solid #00AA00;
            """)
        #TODO rajouter une led orange
        
    def get_resolution_label(self,resol):
        return "800*600"
            
    def closeEvent(self, event):
        """Surcharge pour un arrêt propre."""
        print("🪟 Fermeture de l'interface...")
        
        # Arrêter le thread vidéo
        self.video_thread.stop()
        print("✅ Thread vidéo arrêté")
        
        # Arrêter le timer de la playlist (si présent)
        if hasattr(self, 'playlist_timer'):
            self.playlist_timer.stop()
        event.accept()