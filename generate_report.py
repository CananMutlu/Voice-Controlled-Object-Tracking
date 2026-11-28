from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import datetime

def add_heading(doc, text, level):
    heading = doc.add_heading(text, level=level)
    return heading

def generate_report():
    doc = Document()
    
    # Title
    title = doc.add_heading('Görüntü İşleme ve Nesne Tanıma Proje Raporu', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Author / Date
    date_str = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    date_para = doc.add_paragraph(f"Rapor Tarihi: {date_str}\n")
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 1. Özet (Abstract)
    add_heading(doc, '1. Proje Özeti (Abstract)', 1)
    doc.add_paragraph(
        'Bu proje, video kareleri üzerinde gerçek zamanlı nesne tespiti (Object Detection) ve nesne takibi (Object Tracking) '
        'yapan, kullanıcı etkileşimini artırmak adına entegre bir Grafiksel Kullanıcı Arayüzü (GUI) ve Sesli Komut (Voice Command) '
        'sistemi barındıran gelişmiş bir bilgisayarlı görü (computer vision) uygulamasıdır. Proje kapsamında YOLOv8-World '
        'algoritması ile nesneler tespit edilmekte, ByteTrack algoritması ile takip edilmekte ve Tkinter/Pillow tabanlı modern bir '
        'arayüz ile kontrol sağlanmaktadır.'
    )
    
    # 2. Sistem Mimarisi ve Akış
    add_heading(doc, '2. Sistem Mimarisi ve İş Akışı', 1)
    doc.add_paragraph(
        'Sistem mimarisi temel olarak üç ana bileşenden oluşmaktadır: Görüntü İşleme Motoru, Kullanıcı Arayüzü (GUI) ve '
        'Sesli Komut İşlemcisi. Sistem çalıştığında arka planda bir ses dinleme iş parçacığı (thread) başlatılırken, '
        'ana iş parçacığında Tkinter arayüzü ve OpenCV tabanlı video oynatıcı devreye girmektedir. Kullanıcı arayüz üzerinden '
        'veya mikrofon aracılığıyla eylem (örn: takip et), hedef (örn: insan) ve şekil (örn: kare) belirleyebilmektedir.'
    )
    
    # 3. Kullanılan Algoritmalar
    add_heading(doc, '3. Kullanılan Algoritmalar ve Modeller', 1)
    
    add_heading(doc, '3.1. YOLOv8-World ile Nesne Tespiti', 2)
    doc.add_paragraph(
        'Projede Ultralytics tarafından geliştirilen açık sözlüklü (open-vocabulary) YOLOv8-World modeli kullanılmıştır. '
        'Bu model, daha önce sadece belirli sınıflarla eğitilmiş geleneksel YOLO modellerinin aksine, metin girdisiyle (text prompt) '
        'sınırsız sayıda nesne kategorisini sıfır atışlı (zero-shot) olarak tespit edebilme yeteneğine sahiptir. Uygulamada '
        'özellikle "insan", "araba" ve "basketbol topu" sınıfları tanımlanmıştır.'
    )
    
    add_heading(doc, '3.2. ByteTrack ile Nesne Takibi', 2)
    doc.add_paragraph(
        'Hareket halindeki nesnelerin çerçeveler arasında aynı kimlik (ID) ile tanımlanabilmesi için YOLOv8 içerisine '
        'entegre BoT-SORT / ByteTrack algoritmaları kullanılmaktadır. Bu sayede nesneler anlık olarak kaybolsa dahi '
        'kısa süreli hafıza ile aynı ID üzerinden takip edilebilmektedir.'
    )
    
    add_heading(doc, '3.3. Mesafe Bazlı Hareket / Koşma Tespiti', 2)
    doc.add_paragraph(
        'Nesnenin eylemini ("Koşanları Bul") tespit etmek için ardışık kareler (frame) arasında nesnenin merkez noktaları (cx, cy) '
        'hesaplanmış ve iki nokta arasındaki Öklid Mesafesi (Euclidean Distance) ölçülmüştür. Belirli bir eşik değerinin (threshold) '
        'üzerinde yer değiştiren nesneler "KOŞUYOR" olarak işaretlenmiştir.'
    )
    
    # 4. Kullanıcı Arayüzü ve Kontrol
    add_heading(doc, '4. Kullanıcı Arayüzü (GUI) ve Kontrol Mekanizması', 1)
    doc.add_paragraph(
        'Projede kullanıcı deneyimini artırmak için Tkinter kütüphanesi ile modern bir arayüz tasarlanmıştır. '
        'Arayüz iki ana panelden oluşur: Sol panelde Pillow (PIL) aracılığıyla gömülmüş olan OpenCV video oynatıcısı bulunur. '
        'Sağ panelde ise nesne seçimi (İnsan, Araba, Top), şekil seçimi (Kare, Daire) ve eylem seçimi (Bul, Takip Et, Koşanı Bul, Durdur) '
        'için buton grupları yer alır.'
    )
    
    # 5. Sesli Komut İşleme
    add_heading(doc, '5. Sesli Komut Entegrasyonu', 1)
    doc.add_paragraph(
        'Sistem, Python "SpeechRecognition" kütüphanesi kullanarak Google Speech API üzerinden sesi metne çevirmektedir. '
        'Bu işlem "daemon" thread olarak çalıştığı için videonun akıcılığını engellemez. Kullanıcı "insanı bul" veya "kare çiz" '
        'dediğinde komut algılanarak arayüzdeki durum otomatik olarak güncellenir.'
    )

    # 6. Performans Analizi
    add_heading(doc, '6. Performans Analizi ve Sınırlamalar', 1)
    doc.add_paragraph(
        'Video analizi donanım yoğun bir işlem olduğu için bazı optimizasyonlar yapılmıştır:\n'
        '- Basketbol topu gibi küçük nesnelerde çözünürlük 640x640\'a çıkarılmış, güven eşiği (confidence) 0.15\'e düşürülmüştür.\n'
        '- İnsan veya araba gibi büyük nesnelerde hız kazanmak için çözünürlük 480x480\'de tutulmuş, güven eşiği 0.25 yapılmıştır.\n'
        'Sistem CPU üzerinde saniyede yaklaşık 10-15 kare (FPS) işleyebilirken, uygun bir GPU (CUDA) ortamında bu oran '
        '60 FPS değerlerine ulaşmaktadır.'
    )
    
    # 7. Sonuç ve Gelecek Çalışmalar
    add_heading(doc, '7. Sonuç ve Gelecek Çalışmalar', 1)
    doc.add_paragraph(
        'Geliştirilen bu entegre proje başarıyla çalışmakta olup, hem görsel (GUI) hem işitsel (Ses) komutlarla yönetilebilen '
        'esnek bir yapı sunmaktadır. Gelecek çalışmalarda sisteme daha fazla "eylem" algılama (örn: düşme tespiti, kavga tespiti) '
        've web tabanlı bir bulut mimarisi (FastAPI, React) eklenmesi planlanmaktadır.'
    )

    # Save
    filename = 'Proje_Raporu_Detayli.docx'
    doc.save(filename)
    print(f"Rapor {filename} adıyla başarıyla oluşturuldu!")

if __name__ == '__main__':
    generate_report()
