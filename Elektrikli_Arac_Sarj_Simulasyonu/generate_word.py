# -*- coding: utf-8 -*-
"""
Elektrikli Araç Şarj Simülasyonu - Word Raporu Oluşturucu
README.md içeriğini ve PNG ekran görüntüleri ile Word belgesi üretir.
"""

import os
import sys
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# UTF-8 çıktı garantisi
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOTS_DIR = os.path.join(SCRIPT_DIR, "screenshots")
OUTPUT_FILE = os.path.join(SCRIPT_DIR, "Elektrikli_Arac_Sarj_Simulasyonu_Raporu.docx")

# ─── Renk sabitleri ───
COLOR_DARK = RGBColor(0x0A, 0x0E, 0x1A)
COLOR_PRIMARY = RGBColor(0x1E, 0x40, 0xAF)
COLOR_ACCENT = RGBColor(0x00, 0x96, 0x88)
COLOR_BLACK = RGBColor(0x21, 0x21, 0x21)
COLOR_GRAY = RGBColor(0x60, 0x60, 0x60)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_TABLE_HEADER = "1E40AF"
COLOR_TABLE_ALT = "F0F4FF"
COLOR_GREEN = RGBColor(0x2E, 0x7D, 0x32)
COLOR_RED = RGBColor(0xC6, 0x28, 0x28)


def set_cell_shading(cell, color_hex):
    """Hücre arka plan rengini ayarla."""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_table_cell_text(cell, text, bold=False, color=COLOR_BLACK, size=10, align=WD_ALIGN_PARAGRAPH.LEFT):
    """Tablo hücresine biçimli metin ekle."""
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.name = "Calibri"
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)


def create_styled_table(doc, headers, rows, col_widths=None):
    """Stillendirilmiş tablo oluştur."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Başlık satırı
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        add_table_cell_text(cell, header, bold=True, color=COLOR_WHITE, size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_shading(cell, COLOR_TABLE_HEADER)

    # Veri satırları
    for r_idx, row_data in enumerate(rows):
        for c_idx, cell_text in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            add_table_cell_text(cell, str(cell_text), size=10, align=WD_ALIGN_PARAGRAPH.CENTER)
            if r_idx % 2 == 0:
                set_cell_shading(cell, COLOR_TABLE_ALT)

    # Tablo kenarlıkları
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '  <w:left w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '  <w:right w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)

    if col_widths:
        for r in table.rows:
            for i, w in enumerate(col_widths):
                r.cells[i].width = Cm(w)

    return table


def add_heading_styled(doc, text, level=1):
    """Stillendirilmiş başlık ekle."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = COLOR_PRIMARY
        run.font.name = "Calibri"
    return h


def add_paragraph_styled(doc, text, bold=False, italic=False, size=11, color=COLOR_BLACK, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6):
    """Stillendirilmiş paragraf ekle."""
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = "Calibri"
    return p


def add_image_with_caption(doc, image_path, caption, width=Inches(6.2)):
    """Resim ve altyazı ekle."""
    if os.path.exists(image_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(image_path, width=width)

        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(12)
        run_cap = cap.add_run(caption)
        run_cap.font.size = Pt(9)
        run_cap.font.italic = True
        run_cap.font.color.rgb = COLOR_GRAY
        run_cap.font.name = "Calibri"
    else:
        add_paragraph_styled(doc, f"[Görsel bulunamadı: {image_path}]", italic=True, color=COLOR_RED)


def add_info_box(doc, text, box_type="info"):
    """Bilgi kutusu ekle."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    if box_type == "warning":
        prefix = "⚠ UYARI: "
    elif box_type == "note":
        prefix = "📌 NOT: "
    else:
        prefix = "ℹ "
    run = p.add_run(prefix + text)
    run.font.size = Pt(10)
    run.font.italic = True
    run.font.color.rgb = COLOR_GRAY
    run.font.name = "Calibri"
    # Sol kenarlığı simüle et
    pPr = p._p.get_or_add_pPr()
    ind = parse_xml(f'<w:ind {nsdecls("w")} w:left="360"/>')
    pPr.append(ind)
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="8" w:color="1E40AF"/>'
        f'</w:pBdr>'
    )
    pPr.append(pBdr)


def add_bullet(doc, text, bold_prefix="", size=11):
    """Madde işareti ekle."""
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        run_b = p.add_run(bold_prefix)
        run_b.font.bold = True
        run_b.font.size = Pt(size)
        run_b.font.name = "Calibri"
        run_b.font.color.rgb = COLOR_BLACK
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = "Calibri"
    run.font.color.rgb = COLOR_BLACK
    return p


def create_cover_page(doc):
    """Kapak sayfası oluştur."""
    # Üst boşluk
    for _ in range(6):
        doc.add_paragraph()

    # Başlık
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("ELEKTRİKLİ ARAÇ ŞARJ İSTASYONU SİMÜLASYONU")
    run.font.size = Pt(32)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY
    run.font.name = "Calibri"

    # Alt başlık
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(8)
    run2 = p2.add_run("SimPy ile Elektrikli Araç Şarj İstasyonu\nKapasite Optimizasyonu ve Performans Analizi")
    run2.font.size = Pt(16)
    run2.font.color.rgb = COLOR_ACCENT
    run2.font.name = "Calibri"

    # Çizgi
    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.paragraph_format.space_before = Pt(30)
    p_line.paragraph_format.space_after = Pt(30)
    run_line = p_line.add_run("_" * 60)
    run_line.font.color.rgb = COLOR_PRIMARY
    run_line.font.size = Pt(12)

    # Bilgi alanı
    info_lines = [
        ("Ad Soyad:", "Yaren Balamut"),
        ("Ders:", "Benzetim Programlama"),
        ("Tarih:", "Nisan 2026"),
    ]
    for label, value in info_lines:
        p_info = doc.add_paragraph()
        p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_info.paragraph_format.space_after = Pt(4)
        run_label = p_info.add_run(label + "  ")
        run_label.font.size = Pt(14)
        run_label.font.bold = True
        run_label.font.color.rgb = COLOR_BLACK
        run_label.font.name = "Calibri"
        run_value = p_info.add_run(value)
        run_value.font.size = Pt(14)
        run_value.font.color.rgb = COLOR_GRAY
        run_value.font.name = "Calibri"

    # Alt boşluk ile teknoloji badge
    for _ in range(4):
        doc.add_paragraph()
    p_tech = doc.add_paragraph()
    p_tech.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_tech = p_tech.add_run("Python 3.13  |  SimPy 4.1.1  |  Flask 3.1.0  |  Chart.js 4.4.4")
    run_tech.font.size = Pt(10)
    run_tech.font.color.rgb = COLOR_GRAY
    run_tech.font.name = "Calibri"
    run_tech.font.italic = True

    doc.add_page_break()


def create_toc(doc):
    """İçindekiler sayfası oluştur."""
    add_heading_styled(doc, "İçindekiler", level=1)

    toc_items = [
        "1. Proje Hakkında",
        "2. Amaç ve Hedefler",
        "3. Kullanılan Teknolojiler",
        "4. Sistem Mimarisi",
        "5. Simülasyon Parametreleri",
        "6. Öncelik Sistemi",
        "7. Kurulum ve Çalıştırma",
        "8. Dashboard Görünümü",
        "9. Simülasyon Sonuçları ve Grafikler",
        "10. Optimal Ünite Analizi",
        "11. Sonuç ve Değerlendirme",
    ]
    for item in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(item)
        run.font.size = Pt(12)
        run.font.name = "Calibri"
        run.font.color.rgb = COLOR_BLACK
        # Sol girinti
        pPr = p._p.get_or_add_pPr()
        ind = parse_xml(f'<w:ind {nsdecls("w")} w:left="720"/>')
        pPr.append(ind)

    doc.add_page_break()


def main():
    doc = Document()

    # ─── Sayfa ayarları ───
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # Varsayılan font ayarla
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)
    font.color.rgb = COLOR_BLACK

    # ════════════════════════════════════════════
    # KAPAK SAYFASI
    # ════════════════════════════════════════════
    create_cover_page(doc)

    # ════════════════════════════════════════════
    # İÇİNDEKİLER
    # ════════════════════════════════════════════
    create_toc(doc)

    # ════════════════════════════════════════════
    # 1. PROJE HAKKINDA
    # ════════════════════════════════════════════
    add_heading_styled(doc, "1. Proje Hakkında", level=1)

    add_paragraph_styled(doc,
        "Bu proje, SimPy kesikli olay simülasyon kütüphanesi ve Flask web çatısı kullanılarak "
        "geliştirilmiş bir Elektrikli Araç DC Hızlı Şarj İstasyonu Simülasyonu'dur. "
        "Simülasyon, gerçek dünya şarj istasyonu dinamiklerini modelleyerek, sürücü bekleme "
        "sürelerini 15 dakikanın altında tutmak için gereken optimal şarj ünitesi sayısını "
        "belirlemeyi amaçlar."
    )

    add_paragraph_styled(doc,
        "Proje, canlı bir web dashboard üzerinden gerçek zamanlı olarak izlenebilen, "
        "etkileşimli ve parametre ayarlanabilir bir simülasyon ortamı sunar."
    )

    # ════════════════════════════════════════════
    # 2. AMAÇ VE HEDEFLER
    # ════════════════════════════════════════════
    add_heading_styled(doc, "2. Amaç ve Hedefler", level=1)

    create_styled_table(doc,
        ["Hedef", "Açıklama"],
        [
            ["Ana Hedef", "Sürücü bekleme sürelerini ≤ 15 dk tutacak minimum DC şarj ünitesi sayısını bulmak"],
            ["Maksimum Bekleme", "Hiçbir aracın 30 dk'dan fazla beklememesi"],
            ["Kapasite Analizi", "Farklı ünite sayılarıyla (1-10) karşılaştırmalı analiz"],
            ["Öncelik Yönetimi", "Batarya seviyesi düşük araçlara öncelikli şarj hizmeti"],
            ["Gerçek Zamanlı İzleme", "Web tabanlı canlı dashboard ile simülasyon takibi"],
        ],
        col_widths=[4, 12]
    )

    # ════════════════════════════════════════════
    # 3. KULLANILAN TEKNOLOJİLER
    # ════════════════════════════════════════════
    add_heading_styled(doc, "3. Kullanılan Teknolojiler", level=1)

    create_styled_table(doc,
        ["Teknoloji", "Versiyon", "Kullanım Amacı"],
        [
            ["Python", "3.13", "Ana programlama dili"],
            ["SimPy", "4.1.1", "Kesikli olay simülasyonu (PriorityResource)"],
            ["Flask", "3.1.0", "Web sunucusu ve API endpoints"],
            ["Chart.js", "4.4.4", "Gerçek zamanlı grafik görselleştirme"],
            ["SSE", "-", "Server-Sent Events ile canlı veri akışı"],
            ["HTML/CSS/JS", "-", "Dashboard arayüzü (dark theme)"],
        ],
        col_widths=[3.5, 2.5, 10]
    )

    # ════════════════════════════════════════════
    # 4. SİSTEM MİMARİSİ
    # ════════════════════════════════════════════
    add_heading_styled(doc, "4. Sistem Mimarisi", level=1)

    add_paragraph_styled(doc,
        "Sistem üç katmanlı bir mimari üzerine kuruludur:"
    )

    add_heading_styled(doc, "Kullanıcı Katmanı (Tarayıcı)", level=2)
    add_bullet(doc, " Canlı Dashboard (index.html) – KPI kartları, grafikler, şarj ünite görselleri", bold_prefix="Arayüz:")
    add_bullet(doc, " Slider'lar ile dinamik parametre ayarlama", bold_prefix="Kontrol:")
    add_bullet(doc, " Chart.js ile bekleme süresi trendi ve doluluk grafikleri", bold_prefix="Grafikler:")

    add_heading_styled(doc, "Sunucu Katmanı (Flask – app.py)", level=2)
    add_bullet(doc, " /api/start, /api/stop, /api/pause – Simülasyon kontrolü", bold_prefix="REST API:")
    add_bullet(doc, " /api/stream – Server-Sent Events ile canlı veri akışı", bold_prefix="SSE:")
    add_bullet(doc, " /api/optimize – Toplu analiz çalıştırma", bold_prefix="Optimizasyon:")

    add_heading_styled(doc, "Simülasyon Motoru (SimPy – simulation.py)", level=2)
    add_bullet(doc, " DC şarj üniteleri için öncelikli kaynak yönetimi", bold_prefix="PriorityResource:")
    add_bullet(doc, " Poisson süreci ile rastgele araç üretimi", bold_prefix="Araç Üreteci:")
    add_bullet(doc, " Enerji hesabına dayalı dinamik süre belirleme", bold_prefix="Şarj Süreci:")

    # ════════════════════════════════════════════
    # 5. SİMÜLASYON PARAMETRELERİ
    # ════════════════════════════════════════════
    add_heading_styled(doc, "5. Simülasyon Parametreleri", level=1)

    add_heading_styled(doc, "Ayarlanabilir Parametreler", level=2)

    create_styled_table(doc,
        ["Parametre", "Varsayılan", "Aralık", "Açıklama"],
        [
            ["DC Şarj Ünitesi", "3", "1 – 10", "İstasyondaki eş zamanlı şarj kapasitesi"],
            ["Araç Geliş Aralığı", "5 dk", "1 – 15 dk", "Poisson dağılımlı ortalama geliş süresi"],
            ["Şarj Gücü", "100 kW", "50 – 350 kW", "DC hızlı şarj çıkış gücü"],
            ["Simülasyon Süresi", "8 saat", "1 – 24 saat", "Toplam simülasyon zaman penceresi"],
            ["Hız Çarpanı", "5x", "1x – 50x", "Görselleştirme hızı"],
            ["Şarj Verimi", "%90", "Sabit", "Enerji dönüşüm verimliliği"],
            ["Hedef Batarya", "%80", "Sabit", "Her aracın şarj hedefi"],
        ],
        col_widths=[3.5, 2.5, 2.5, 7.5]
    )

    add_heading_styled(doc, "Araç Tipleri ve Batarya Kapasiteleri", level=2)

    create_styled_table(doc,
        ["Araç Tipi", "Min Kapasite (kWh)", "Max Kapasite (kWh)"],
        [
            ["Sedan", "40", "60"],
            ["SUV", "60", "85"],
            ["Ticari", "80", "100"],
        ],
        col_widths=[5, 5.5, 5.5]
    )

    # ════════════════════════════════════════════
    # 6. ÖNCELİK SİSTEMİ
    # ════════════════════════════════════════════
    add_heading_styled(doc, "6. Öncelik Sistemi", level=1)

    add_paragraph_styled(doc,
        "Simülasyon, PriorityResource kullanarak batarya seviyesine göre "
        "4 kademeli önceliklendirme uygular. Bataryası kritik seviyedeki araçlar "
        "kuyrukta diğer araçların önüne geçer."
    )

    create_styled_table(doc,
        ["Öncelik", "Seviye", "Batarya Aralığı", "Açıklama"],
        [
            ["P1", "Acil", "< %10", "Bataryası kritik seviyede, en öncelikli"],
            ["P2", "Yüksek", "%10 – %20", "Düşük batarya, yüksek öncelik"],
            ["P3", "Normal", "%20 – %30", "Standart şarj ihtiyacı"],
            ["P4", "Düşük", "> %30", "Yeterli batarya, en düşük öncelik"],
        ],
        col_widths=[2, 2.5, 3.5, 8]
    )

    add_info_box(doc, "P1 öncelikli bir araç geldiğinde, kuyrukta bekleyen P4 araçların önüne geçer.")

    # ════════════════════════════════════════════
    # 7. KURULUM VE ÇALIŞTIRMA
    # ════════════════════════════════════════════
    add_heading_styled(doc, "7. Kurulum ve Çalıştırma", level=1)

    add_heading_styled(doc, "Gereksinimler", level=2)
    add_bullet(doc, " 3.10+", bold_prefix="Python")
    add_bullet(doc, " paket yöneticisi", bold_prefix="pip")

    add_heading_styled(doc, "Terminal Komutları", level=2)

    commands = [
        "# 1. Proje dizinine git",
        "cd Elektrikli_Arac_Sarj_Simulasyonu",
        "",
        "# 2. Sanal ortam oluştur",
        "python -m venv venv",
        "",
        "# 3. Sanal ortamı aktifleştir (Windows)",
        "venv\\Scripts\\activate",
        "",
        "# 4. Bağımlılıkları kur",
        "pip install -r requirements.txt",
        "",
        "# 5. Uygulamayı başlat",
        "python app.py",
    ]

    for cmd in commands:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(cmd)
        run.font.size = Pt(10)
        run.font.name = "Consolas"
        if cmd.startswith("#"):
            run.font.color.rgb = COLOR_GRAY
            run.font.italic = True
        else:
            run.font.color.rgb = COLOR_PRIMARY
            run.font.bold = True
        pPr = p._p.get_or_add_pPr()
        ind = parse_xml(f'<w:ind {nsdecls("w")} w:left="720"/>')
        pPr.append(ind)

    add_info_box(doc,
        "Bağımlılıklar sanal ortam içine kurulmalıdır. Sanal ortam aktif değilse "
        "'ModuleNotFoundError: No module named flask' hatası alınır.", "warning"
    )

    add_paragraph_styled(doc, "Tarayıcıda http://127.0.0.1:5000 adresine giderek dashboard kullanılabilir.")

    add_heading_styled(doc, "Bağımlılıklar", level=2)
    create_styled_table(doc,
        ["Paket", "Versiyon"],
        [
            ["SimPy", "4.1.1"],
            ["Flask", "3.1.0"],
        ],
        col_widths=[8, 8]
    )

    doc.add_page_break()

    # ════════════════════════════════════════════
    # 8. DASHBOARD GÖRÜNÜMÜ
    # ════════════════════════════════════════════
    add_heading_styled(doc, "8. Dashboard Görünümü", level=1)

    add_heading_styled(doc, "Genel Dashboard – Simülasyon Çalışırken", level=2)

    add_paragraph_styled(doc,
        "Aşağıdaki görüntü, simülasyonun aktif olarak çalıştığı anı göstermektedir. "
        "Üst kısımda ilerleme çubuğu, KPI kartları, şarj üniteleri, bekleme kuyruğu ve "
        "sol panelde kontrol ayarları görünmektedir."
    )

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "08_simulasyon_calisirken.png"),
        "Şekil 1: Dashboard Genel Görünüm – Simülasyon aktif çalışırken tüm bileşenlerin anlık durumu"
    )

    add_paragraph_styled(doc, "Dashboard Bileşenleri:", bold=True, size=11)
    add_bullet(doc, " Simülasyonun yüzde kaçının tamamlandığını gösterir", bold_prefix="İlerleme Çubuğu:")
    add_bullet(doc, " Şarj edilen araç sayısı, ortalama bekleme, doluluk oranı, 15dk üzeri bekleyen", bold_prefix="KPI Kartları:")
    add_bullet(doc, " Her ünitenin anlık durumu ve şarj yüzdesi", bold_prefix="Şarj Ünite Görselleri:")
    add_bullet(doc, " Sıradaki araçlar ve öncelik seviyeleri", bold_prefix="Bekleme Kuyruğu:")
    add_bullet(doc, " Parametre ayarları ve simülasyon kontrol butonları", bold_prefix="Kontrol Paneli:")

    add_heading_styled(doc, "KPI Kartları ve Şarj Üniteleri", level=2)

    add_paragraph_styled(doc,
        "Simülasyonun tamamlanmasının ardından elde edilen temel performans göstergeleri "
        "ve şarj ünitelerinin son durumu:"
    )

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "02_kpi_sarj_uniteleri.png"),
        "Şekil 2: KPI Kartları ve Şarj Üniteleri – Simülasyon sonrasında toplam şarj edilen araç, "
        "ortalama bekleme süresi, doluluk oranı ve hedef aşımı metrikleri"
    )

    add_paragraph_styled(doc, "KPI Metrikleri:", bold=True, size=11)
    add_bullet(doc, " Simülasyon süresince toplam şarj edilen araç sayısı", bold_prefix="Şarj Edilen:")
    add_bullet(doc, " Tüm araçların ortalama bekleme süresi", bold_prefix="Ort. Bekleme (dk):")
    add_bullet(doc, " Şarj ünitelerinin ne kadar süre meşgul kaldığı (%)", bold_prefix="Doluluk Oranı:")
    add_bullet(doc, " Hedefin üzerinde bekleyen araç sayısı", bold_prefix=">15dk Bekleyen:")

    doc.add_page_break()

    # ════════════════════════════════════════════
    # 9. SİMÜLASYON SONUÇLARI VE GRAFİKLER
    # ════════════════════════════════════════════
    add_heading_styled(doc, "9. Simülasyon Sonuçları ve Grafikler", level=1)

    add_heading_styled(doc, "Bekleme Kuyruğu ve Öncelik Dağılımı", level=2)

    add_paragraph_styled(doc,
        "3 ünitelik bir konfigürasyonda, yoğun saatlerde kuyruk uzunluğunun nasıl arttığı "
        "görülmektedir. Renkler, araçların öncelik seviyelerini temsil eder:"
    )

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "03_bekleme_kuyrugu.png"),
        "Şekil 3: Bekleme Kuyruğu ve Öncelik Renkleri – Kuyrukta bekleyen araçların "
        "P1 (Acil), P2 (Yüksek), P3 (Normal), P4 (Düşük) öncelik seviyelerine göre dağılımı"
    )

    add_bullet(doc, " Kırmızı kenarlıklı araçlar: P1 (Acil) ve P2 (Yüksek) öncelikli", bold_prefix="Acil:")
    add_bullet(doc, " Mavi/Cyan kenarlıklı araçlar: P3 (Normal) öncelikli", bold_prefix="Normal:")
    add_bullet(doc, " Gri kenarlıklı araçlar: P4 (Düşük) öncelikli", bold_prefix="Düşük:")

    add_heading_styled(doc, "Bekleme Süresi Trendi ve Doluluk Grafikleri", level=2)

    add_paragraph_styled(doc,
        "Sol grafik bekleme süresi trendini, sağ grafik ise doluluk oranı ve kuyruk "
        "uzunluğunu zaman ekseninde göstermektedir:"
    )

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "04_grafikler_trend.png"),
        "Şekil 4: Bekleme Süresi Trendi ve Doluluk & Kuyruk Grafikleri – Sol tarafta ortalama "
        "ve maksimum bekleme süreleri, sağ tarafta doluluk oranı ile kuyruk uzunluğu zaman serisi"
    )

    add_paragraph_styled(doc, "Sol Grafik – Bekleme Süresi Trendi:", bold=True, size=11)
    add_bullet(doc, " Yeşil çizgi: Ortalama bekleme süresi (dk)", bold_prefix="Ortalama:")
    add_bullet(doc, " Kırmızı kesikli çizgi: Maksimum bekleme süresi (dk)", bold_prefix="Maksimum:")
    add_bullet(doc, " Sarı kesikli çizgi: 15 dk hedef sınırı", bold_prefix="Hedef:")

    add_paragraph_styled(doc, "Sağ Grafik – Doluluk & Kuyruk:", bold=True, size=11)
    add_bullet(doc, " Mavi çizgi: Doluluk oranı (%)", bold_prefix="Doluluk:")
    add_bullet(doc, " Mor çizgi: Kuyrukta bekleyen araç sayısı", bold_prefix="Kuyruk:")

    add_info_box(doc,
        "3 ünite ile simülasyonun ilerleyen dakikalarında bekleme süreleri ve kuyruk "
        "uzunluğu hızla artmaktadır. Bu durum, 3 ünitenin bu trafik yoğunluğu için "
        "yetersiz olduğunu göstermektedir."
    )

    add_heading_styled(doc, "Olay Günlüğü ve Öncelik Sistemi", level=2)

    add_paragraph_styled(doc,
        "Sol panel, canlı olay günlüğünü ve öncelik sistemi açıklamasını içerir:"
    )

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "05_olay_gunlugu_oncelik.png"),
        "Şekil 5: Olay Günlüğü ve Öncelik Sistemi – Canlı olay akışı ile araç geliş, "
        "şarj başlama ve tamamlanma bilgilerinin kronolojik gösterimi"
    )

    add_paragraph_styled(doc, "Olay Türleri:", bold=True, size=11)
    add_bullet(doc, " Sarı: Araç geldi (tip, batarya seviyesi, öncelik bilgisi)", bold_prefix="Geliş:")
    add_bullet(doc, " Yeşil: Şarj başladı (bekleme süresi, tahmini şarj süresi)", bold_prefix="Şarj:")
    add_bullet(doc, " Mavi: Şarj tamamlandı", bold_prefix="Tamamlandı:")

    add_heading_styled(doc, "Dashboard Tamamlanmış Görünüm", level=2)

    add_paragraph_styled(doc, "Simülasyon tamamlandığında dashboard'un son durumu:")

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "01_dashboard_genel.png"),
        "Şekil 6: Dashboard Tamamlanmış Durum – Simülasyon sona erdikten sonra tüm "
        "KPI kartlarının, şarj ünitelerinin ve grafiklerin nihai görünümü"
    )

    doc.add_page_break()

    # ════════════════════════════════════════════
    # 10. OPTİMAL ÜNİTE ANALİZİ
    # ════════════════════════════════════════════
    add_heading_styled(doc, "10. Optimal Ünite Analizi", level=1)

    add_paragraph_styled(doc,
        "Optimal ünite analizi, 1'den 10'a kadar farklı DC şarj ünitesi sayısıyla "
        "simülasyonu 3'er kez çalıştırarak, 15 dakikalık bekleme hedefini karşılayan "
        "minimum ünite sayısını otomatik olarak belirler."
    )

    add_heading_styled(doc, "Analiz Sonucu", level=2)

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "06_optimal_analiz.png"),
        "Şekil 7: Optimal Ünite Analizi – Farklı ünite sayılarına göre ortalama bekleme "
        "sürelerinin grafiksel karşılaştırması ve optimal değerin belirlenmesi"
    )

    add_paragraph_styled(doc,
        "Bulgu: Optimal DC şarj ünitesi sayısı 8 olarak belirlenmiştir. "
        "8 ünite ile ortalama bekleme süresi 15 dakikanın altında kalmaktadır.",
        bold=True, color=COLOR_GREEN
    )

    add_heading_styled(doc, "Detaylı Karşılaştırma Tablosu", level=2)

    add_image_with_caption(doc,
        os.path.join(SCREENSHOTS_DIR, "07_optimal_tablo.png"),
        "Şekil 8: Optimal Ünite Analizi – 1'den 10'a kadar her ünite sayısı için "
        "ortalama bekleme, maksimum bekleme ve hedef aşımı değerlerinin karşılaştırma tablosu"
    )

    create_styled_table(doc,
        ["Ünite Sayısı", "Ort. Bekleme", "Maks. Bekleme", ">15dk Araç", "Hedef"],
        [
            ["1", "~61 dk", "~317 dk", "~11", "✗"],
            ["2", "~64 dk", "~280 dk", "~16", "✗"],
            ["3", "~40 dk", "~244 dk", "~25", "✗"],
            ["4", "~29 dk", "~180 dk", "~21", "✗"],
            ["5", "~20 dk", "~100 dk", "~14", "✗"],
            ["6", "~8 dk", "~60 dk", "~5", "✗"],
            ["7", "~3 dk", "~35 dk", "~1", "✗"],
            ["8", "~1 dk", "~15 dk", "0", "✓ BAŞARILI"],
            ["9", "~0 dk", "~8 dk", "0", "✓ BAŞARILI"],
            ["10", "~0 dk", "~3 dk", "0", "✓ BAŞARILI"],
        ],
        col_widths=[2.5, 3, 3, 3, 4.5]
    )

    add_info_box(doc,
        "Ünite sayısı arttıkça bekleme süreleri üstel olarak düşmektedir. "
        "8 ünite, hedefleri karşılayan en ekonomik çözümdür."
    )

    doc.add_page_break()

    # ════════════════════════════════════════════
    # 11. SONUÇ VE DEĞERLENDİRME
    # ════════════════════════════════════════════
    add_heading_styled(doc, "11. Sonuç ve Değerlendirme", level=1)

    add_heading_styled(doc, "Temel Bulgular", level=2)

    add_paragraph_styled(doc, "1. 3 ünite yetersizdir:", bold=True)
    add_paragraph_styled(doc,
        "Varsayılan 3 DC ünite konfigürasyonu ile ortalama bekleme süresi 40 dakikanın "
        "üzerine çıkmakta, kuyruk sürekli büyümektedir."
    )

    add_paragraph_styled(doc, "2. Optimal sayı 8 ünitedir:", bold=True)
    add_bullet(doc, " ~1 dk (hedef: ≤ 15 dk)", bold_prefix="Ortalama bekleme süresi:")
    add_bullet(doc, " ~15 dk (hedef: ≤ 30 dk)", bold_prefix="Maksimum bekleme süresi:")
    add_bullet(doc, " 0", bold_prefix="15 dakikayı aşan araç sayısı:")

    add_paragraph_styled(doc, "3. Öncelik sistemi etkilidir:", bold=True)
    add_paragraph_styled(doc,
        "PriorityResource kullanımı sayesinde, bataryası kritik seviyede (%10 altı) olan "
        "araçlar kuyrukta öne alınarak acil durumlar yönetilebilmektedir."
    )

    add_paragraph_styled(doc, "4. Poisson dağılımı gerçekçidir:", bold=True)
    add_paragraph_styled(doc,
        "Araç geliş aralıklarının üstel dağılım (expovariate) ile modellenmesi, gerçek "
        "dünyadaki rastgele geliş paternlerini başarıyla yansıtmaktadır."
    )

    add_heading_styled(doc, "SimPy'nin Rolü", level=2)

    add_bullet(doc, " DC şarj üniteleri için öncelikli kuyruk yönetimi", bold_prefix="PriorityResource:")
    add_bullet(doc, " Kesikli olay simülasyonu motoru olarak görev yaptı", bold_prefix="Environment:")
    add_bullet(doc, " Araç geliş ve şarj süreçleri bağımsız süreçler olarak modellendi", bold_prefix="Process:")
    add_bullet(doc, " Şarj süreleri, enerji hesabına dayalı olarak dinamik belirlendi", bold_prefix="Timeout:")

    add_heading_styled(doc, "Projenin Katkıları", level=2)

    add_bullet(doc, "Gerçek zamanlı web tabanlı dashboard ile simülasyon sonuçlarının canlı izlenmesi")
    add_bullet(doc, "Parametre ayarlama ile farklı senaryoların hızlıca test edilebilmesi")
    add_bullet(doc, "Otomatik optimizasyon analizi ile veri odaklı karar desteği")
    add_bullet(doc, "Dark theme modern arayüz tasarımı ile kullanıcı deneyimi")

    # ─── Son sayfa: imza ───
    doc.add_paragraph()
    doc.add_paragraph()
    p_final = doc.add_paragraph()
    p_final.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_final.paragraph_format.space_before = Pt(40)
    run_f = p_final.add_run("_" * 50)
    run_f.font.color.rgb = COLOR_PRIMARY

    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_n = p_name.add_run("Yaren Balamut")
    run_n.font.size = Pt(14)
    run_n.font.bold = True
    run_n.font.color.rgb = COLOR_BLACK
    run_n.font.name = "Calibri"

    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_c = p_course.add_run("Benzetim Programlama | 2026")
    run_c.font.size = Pt(12)
    run_c.font.color.rgb = COLOR_GRAY
    run_c.font.name = "Calibri"

    # ─── Kaydet ───
    doc.save(OUTPUT_FILE)
    print(f"✅ Word belgesi başarıyla oluşturuldu: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
