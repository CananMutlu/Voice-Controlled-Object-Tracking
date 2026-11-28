import speech_recognition as sr
import threading

class CommandProcessor:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # State variables that main.py will read
        self.current_action = "detect" # "detect", "track", "stop"
        self.target_object = "person"  # "person", "car", vb.
        self.shape_to_draw = "square"  # "square", "circle"
        
        # Start threads for listening
        self.voice_thread = threading.Thread(target=self._listen_voice_continuous, daemon=True)
        self.text_thread = threading.Thread(target=self._listen_text_continuous, daemon=True)
        
        self.voice_thread.start()
        self.text_thread.start()
        
        print("\n--- Komut Sistemi Başlatıldı ---")
        print("Sesli komut vermek için konuşun veya terminalden yazın.")
        print("Örnek komutlar:")
        print("  - 'insanı bul' / 'oyuncuları takip et'")
        print("  - 'koşan kişiyi belirle' / 'koşanları bul'")
        print("  - 'topu bul' / 'topu takip et'")
        print("  - 'kare çiz' / 'daire çiz'")
        print("  - 'takibi durdur'")
        print("--------------------------------\n")

    def _process_text(self, text):
        text = text.lower()
        print(f"[Algılanan Komut]: {text}")
        
        # Object mapping
        if any(word in text for word in ["insan", "kişi", "adam", "kadın", "oyuncu", "yaya"]):
            self.target_object = "person"
        elif any(word in text for word in ["araba", "araç", "otomobil"]):
            self.target_object = "car"
        elif any(word in text for word in ["top", "basket", "basketbol"]):
            self.target_object = "basketball"
            
        # Shape mapping
        if any(word in text for word in ["kare", "kutu", "dikdörtgen"]):
            self.shape_to_draw = "square"
        elif any(word in text for word in ["daire", "yuvarlak", "çember"]):
            self.shape_to_draw = "circle"
            
        # Action mapping
        if any(word in text for word in ["koşan", "koş"]):
            self.current_action = "run_detect"
            self.target_object = "person" # Koşan sadece insan olur
            print(f"-> Eylem güncellendi: Koşan kişiler tespit ediliyor, şekil: {self.shape_to_draw}")
        elif any(word in text for word in ["takip et", "izle", "takibi başlat"]):
            self.current_action = "track"
            print(f"-> Eylem güncellendi: {self.target_object} takip ediliyor, şekil: {self.shape_to_draw}")
        elif any(word in text for word in ["bul", "tespit et", "göster"]):
            self.current_action = "detect"
            print(f"-> Eylem güncellendi: {self.target_object} tespit ediliyor, şekil: {self.shape_to_draw}")
        elif any(word in text for word in ["durdur", "iptal", "bırak"]):
            self.current_action = "stop"
            print("-> Eylem güncellendi: İşlem durduruldu.")

    def _listen_voice_continuous(self):
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
            while True:
                try:
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                    text = self.recognizer.recognize_google(audio, language="tr-TR")
                    self._process_text(text)
                except sr.WaitTimeoutError:
                    pass
                except sr.UnknownValueError:
                    pass
                except sr.RequestError as e:
                    print(f"[Ses Hatası] API'ye ulaşılamadı: {e}")
                except Exception as e:
                    pass # Ignore other mic errors for smooth running

    def _listen_text_continuous(self):
        while True:
            try:
                text = input()
                if text.strip():
                    self._process_text(text)
            except EOFError:
                break
            except Exception:
                pass

    def set_state(self, action=None, target=None, shape=None):
        if action:
            self.current_action = action
        if target:
            self.target_object = target
        if shape:
            self.shape_to_draw = shape
        print(f"[Arayüz Komutu] Eylem: {self.current_action}, Hedef: {self.target_object}, Şekil: {self.shape_to_draw}")

    def get_state(self):
        return {
            "action": self.current_action,
            "target": self.target_object,
            "shape": self.shape_to_draw
        }
