import cv2
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from ultralytics import YOLO
from voice_command import CommandProcessor

# YOLO class id mappings (updated for YOLO-World)
CLASS_MAP = {
    "person": 0,
    "basketball": 1,
    "car": 2
}

def draw_shape(frame, box, shape_type, color=(0, 255, 0), thickness=2):
    x1, y1, x2, y2 = map(int, box)
    if shape_type == "square":
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
    elif shape_type == "circle":
        center_x = int((x1 + x2) / 2)
        center_y = int((y1 + y2) / 2)
        radius = int(max(x2 - x1, y2 - y1) / 2)
        cv2.circle(frame, (center_x, center_y), radius, color, thickness)

class VideoApp:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)
        
        # Stil ayarları
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        
        # Ana çerçeve
        self.main_frame = ttk.Frame(self.window)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Video gösterimi için Canvas (Sol taraf)
        self.canvas_width = 800
        self.canvas_height = 600
        self.canvas = tk.Canvas(self.main_frame, width=self.canvas_width, height=self.canvas_height, bg="black")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Kontrol Paneli (Sağ taraf)
        self.control_frame = ttk.Frame(self.main_frame, width=300)
        self.control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        
        # Başlık
        ttk.Label(self.control_frame, text="Kontrol Paneli", font=("Helvetica", 16, "bold")).pack(pady=10)
        
        # Command Processor
        self.command_processor = CommandProcessor()
        
        # UI Elemanları
        self._build_ui()
        
        # YOLO Modeli Yükle
        print("YOLO-World modeli yükleniyor... Lütfen bekleyin.")
        self.model = YOLO('yolov8s-world.pt')
        self.model.set_classes(["person", "basketball", "car"])
        
        # Video Başlat
        import os
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.video_path = os.path.join(base_dir, "sample_video.mp4")
        self.vid = cv2.VideoCapture(self.video_path)
        
        self.track_history = {} # ID bazlı önceki konumlar
        
        # Canvas image item (to prevent memory leaks by creating a new image every frame)
        self.image_item = self.canvas.create_image(self.canvas_width//2, self.canvas_height//2, anchor=tk.CENTER)
        
        self.delay = 15 # ms
        self.window.after(self.delay, self.update)

        
    def _build_ui(self):
        # Hedef Seçimi
        ttk.Label(self.control_frame, text="1. Hedef Seçin", font=("Helvetica", 12, "bold")).pack(anchor=tk.W, pady=(10, 5))
        targets = [("İnsan", "person"), ("Araba", "car"), ("Basketbol Topu", "basketball")]
        for text, val in targets:
            ttk.Button(self.control_frame, text=text, command=lambda v=val: self.command_processor.set_state(target=v)).pack(fill=tk.X, pady=2)
            
        # Şekil Seçimi
        ttk.Label(self.control_frame, text="2. Şekil Seçin", font=("Helvetica", 12, "bold")).pack(anchor=tk.W, pady=(15, 5))
        shapes = [("Kare", "square"), ("Daire", "circle")]
        for text, val in shapes:
            ttk.Button(self.control_frame, text=text, command=lambda v=val: self.command_processor.set_state(shape=v)).pack(fill=tk.X, pady=2)
            
        # Eylem Seçimi
        ttk.Label(self.control_frame, text="3. Eylem Seçin", font=("Helvetica", 12, "bold")).pack(anchor=tk.W, pady=(15, 5))
        actions = [
            ("Sadece Bul (Detect)", "detect"), 
            ("Takip Et (Track)", "track"), 
            ("Koşanları Bul", "run_detect"),
            ("İşlemi Durdur", "stop")
        ]
        for text, val in actions:
            # Koşanları bul eyleminde hedefi otomatik "person" yap
            if val == "run_detect":
                cmd = lambda v=val: self.command_processor.set_state(action=v, target="person")
            else:
                cmd = lambda v=val: self.command_processor.set_state(action=v)
            ttk.Button(self.control_frame, text=text, command=cmd).pack(fill=tk.X, pady=2)
            
        # Durum Bilgisi
        self.status_label = ttk.Label(self.control_frame, text="Mevcut Durum: Bekleniyor...", foreground="blue", font=("Helvetica", 10, "italic"), wraplength=250)
        self.status_label.pack(side=tk.BOTTOM, pady=20)
        
    def update(self):
        ret, frame = self.vid.read()
        if not ret:
            self.vid.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.vid.read()
            
        if ret:
            # Get state
            state = self.command_processor.get_state()
            action = state["action"]
            target = state["target"]
            shape = state["shape"]
            
            # Güncel durumu arayüze yaz
            self.status_label.config(text=f"Eylem: {action.upper()}\nHedef: {target.upper()}\nŞekil: {shape.upper()}")
            
            target_class_id = CLASS_MAP.get(target, 0)
            conf_thres = 0.15 if target == "basketball" else 0.25
            img_size = 640 if target == "basketball" else 480
            
            if action == "detect":
                results = self.model(frame, classes=[target_class_id], conf=conf_thres, imgsz=img_size, verbose=False)
                for r in results:
                    for box in r.boxes:
                        b = box.xyxy[0].cpu().numpy()
                        draw_shape(frame, b, shape, color=(255, 0, 0), thickness=2)
                        
            elif action in ["track", "run_detect"]:
                results = self.model.track(frame, classes=[target_class_id], persist=True, conf=conf_thres, imgsz=img_size, verbose=False)
                for r in results:
                    if r.boxes.id is not None:
                        track_ids = r.boxes.id.cpu().numpy()
                        coords = r.boxes.xyxy.cpu().numpy()
                        for t_id, b in zip(track_ids, coords):
                            t_id_int = int(t_id)
                            cx = (b[0] + b[2]) / 2
                            cy = (b[1] + b[3]) / 2
                            
                            is_running = False
                            if t_id_int in self.track_history:
                                prev_cx, prev_cy = self.track_history[t_id_int]
                                distance = ((cx - prev_cx)**2 + (cy - prev_cy)**2)**0.5
                                if distance > 15.0:
                                    is_running = True
                            
                            self.track_history[t_id_int] = (cx, cy)
                            
                            if action == "run_detect":
                                if is_running:
                                    draw_shape(frame, b, shape, color=(0, 0, 255), thickness=3)
                                    cv2.putText(frame, "KOSUYOR", (int(b[0]), int(b[1]-15)), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)
                            else:
                                draw_shape(frame, b, shape, color=(0, 255, 0), thickness=3)
                                cv2.putText(frame, f"ID: {t_id_int}", (int(b[0]), int(b[1]-15)), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

            # OpenCV görüntüsünü Tkinter'a uyumlu hale getir
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w = frame_rgb.shape[:2]
            scale = min(self.canvas_width/w, self.canvas_height/h)
            new_w, new_h = int(w*scale), int(h*scale)
            frame_resized = cv2.resize(frame_rgb, (new_w, new_h), interpolation=cv2.INTER_AREA)
            
            self.photo = ImageTk.PhotoImage(image=Image.fromarray(frame_resized))
            self.canvas.itemconfig(self.image_item, image=self.photo)
            
        self.window.after(self.delay, self.update)
        
    def __del__(self):
        if hasattr(self, 'vid') and self.vid.isOpened():
            self.vid.release()

def main():
    root = tk.Tk()
    window_width = 1150
    window_height = 650
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    center_x = int(screen_width/2 - window_width / 2)
    center_y = int(screen_height/2 - window_height / 2)
    root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')
    
    app = VideoApp(root, "Video Analiz ve Sesli Komut Sistemi")
    
    def on_closing():
        root.quit()
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == '__main__':
    main()
