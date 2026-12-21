"""Koordinat pada foto tegak 600 x 800. Titik (0, 0) ada di kiri atas."""
import cv2
import numpy as np

# Nomor foto utama dan bukti lokasi, sesuai nama berkas di data/raw.
PASANGAN = {4025: 4026, 4027: 4028, 4030: 4031, 4032: 4069, 4034: 4060,
            4036: 4066, 4038: 4059, 4061: 4062, 4064: 4065, 4067: 4068}

# Garis luar kasar untuk trimap. Radius pita unknown berbeda sesuai jenis tepi.
KONTUR = {
    4025: (7, [(278,386),(288,367),(311,356),(345,355),(375,365),(390,381),
               (401,388),(401,405),(391,408),(391,422),(404,445),(401,474),
               (381,641),(370,659),(347,673),(314,675),(286,662),(269,640),
               (262,447),(278,417),(272,415),(271,389)]),
    4027: (8, [(100,472),(109,467),(113,435),(130,388),(139,333),(158,270),
               (184,234),(214,212),(260,194),(301,194),(368,207),(402,230),
               (429,263),(432,289),(459,385),(462,412),(491,422),(486,458),
               (487,543),(474,638),(464,648),(400,668),(267,683),(193,683),
               (168,670),(148,614),(134,614),(122,593),(132,573)]),
    4030: (6, [(215,413),(183,401),(164,383),(162,349),(173,321),(200,297),
               (239,282),(266,284),(345,303),(349,312),(468,351),(489,369),
               (495,395),(491,429),(478,450),(457,457),(476,469),(487,496),
               (486,536),(472,569),(454,580),(298,577),(191,564),(158,549),
               (141,523),(135,484),(142,448),(167,424),(191,417)]),
    4036: (10, [(104,288),(132,270),(180,284),(222,281),(299,292),(354,318),
                (403,340),(472,370),(516,414),(558,439),(567,492),(512,500),
                (524,521),(467,501),(394,526),(346,555),(316,562),(294,560),
                (292,584),(275,799),(257,799),(271,584),(272,550),(209,517),
                (172,482),(155,433),(135,375)]),
    4064: (8, [(193,799),(191,780),(203,761),(193,715),(198,699),(218,679),
               (213,646),(225,630),(208,586),(218,555),(240,498),(263,481),
               (260,461),(271,422),(274,349),(306,188),(329,157),(352,134),
               (361,88),(398,100),(416,81),(437,93),(448,162),(441,433),
               (450,473),(425,491),(420,522),(406,531),(423,581),(409,625),
               (358,689),(302,722),(256,749),(268,769),(267,799),(224,799),
               (232,758),(204,799)])
}


def trimap(nomor):
    radius, titik = KONTUR[nomor]
    mask = np.zeros((800, 600), np.uint8)
    cv2.fillPoly(mask, [np.array(titik, np.int32)], 255)
    tri = pita(mask, radius)
    if nomor == 4036:
        # Gagang lebih tipis dari dua kali radius. Tandai bagian tengahnya.
        cv2.line(tri, (282, 571), (265, 799), 255, 4)
        cv2.line(tri, (122, 315), (150, 379), 128, 26)
        cv2.line(tri, (459, 504), (526, 520), 128, 21)
    return tri


def pita(mask, radius):
    ukuran = (2 * radius + 1,) * 2
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, ukuran)
    dalam = cv2.erode(mask, kernel)
    luar = cv2.dilate(mask, kernel)
    return np.where(dalam == luar, dalam, 128).astype(np.uint8)


# Acuan terpisah dari trimap dan hasil solver. Titik lokal pada dua crop 200 px.
CROP = {4025: (240, 325), 4036: (380, 345)}


def acuan(nomor):
    """Rasterisasi kontur pada resolusi 4x untuk menghitung cakupan subpiksel."""
    a = np.zeros((800, 800), np.uint8)

    def isi(nilai, titik):
        cv2.fillPoly(a, [np.rint(np.array(titik) * 4).astype(np.int32)], nilai)

    if nomor == 4025:
        isi(255, [(25,200),(23,148),(22,132),(22.5,119),(25,109),(30,100),
                  (38,90),(35,92),(32,91),(31,84),(33,76),(33,71),(30,68),
                  (30,64),(34,60),(40,59),(42,53),(46,47),(52,42),(61,37),
                  (70,33),(80,31),(91,29.5),(108,30),(120,32.5),(130,36.5),
                  (140,42.5),(146,49),(150,55),(159,58),(158,64),(162,75),
                  (160,82),(151,81),(150,96),(155,102),(160,110),(164,122),
                  (164,138),(161,150),(159,175),(156,200)])
        isi(100, [(33,70),(37,73),(36,80),(33,82)])
        isi(0, [(38,90),(39,85),(39,89)])
    else:
        # Pita luar serabut renggang, bagian tengah lebih rapat.
        isi(100, [(0,0),(30,0),(40,6),(58,6),(70,14),(88,16),(96,34),
                  (109,40),(123,56),(138,62),(143,79),(160,76),(177,93),
                  (183,101),(181,121),(185,128),(190,134),(187,143),(193,146),
                  (188,150),(148,155),(151,166),(142,170),(145,179),(115,171),
                  (88,160),(76,161),(0,191)])
        isi(185, [(0,0),(21,0),(39,8),(56,7),(70,15),(80,17),(92,33),
                  (113,44),(110,49),(122,55),(116,60),(135,61),(131,69),
                  (142,75),(142,81),(159,80),(164,84),(157,91),(177,94),
                  (169,99),(181,101),(179,114),(182,116),(164,121),(184,127),
                  (150,134),(189,136),(173,141),(190,147),(157,151),(125,153),
                  (148,165),(136,166),(142,178),(89,159),(78,159),(0,191)])
        isi(255, [(0,0),(17,0),(29,9),(50,9),(67,16),(81,24),(80,37),
                  (94,33),(103,41),(106,51),(118,73),(135,71),(143,86),
                  (158,82),(161,94),(177,101),(180,110),(162,118),(146,122),
                  (133,127),(117,140),(130,147),(134,153),(112,153),(140,174),
                  (91,159),(79,159),(40,169),(14,180),(13,184),(0,191)])
        for x, y, x2, y2 in [(116,141,150,131),(128,144,178,133),(134,147,189,146),
                             (121,152,187,149),(106,158,150,169),(130,81,138,67),
                             (118,69,136,63),(145,104,177,93),(140,116,182,108)]:
            cv2.line(a, (4*x,4*y), (4*x2,4*y2), 235, 3)
    return cv2.resize(a, (200, 200), interpolation=cv2.INTER_AREA) / 255.0


def editor(rgb, nomor, tujuan):
    """Lukis alpha di atas foto asli, tanpa menampilkan prediksi closed-form."""
    import matplotlib.pyplot as plt
    from PIL import Image

    x, y = CROP[nomor]
    foto = rgb[y:y+200, x:x+200]
    if tujuan.exists():
        with Image.open(tujuan) as im:
            alpha = np.array(im.convert("L"))
    else:
        alpha = np.zeros((200, 200), np.uint8)
    fig, (kiri, kanan) = plt.subplots(1, 2, figsize=(12, 7))
    kiri.imshow(foto, interpolation="nearest")
    lapisan = kiri.imshow(alpha, cmap="autumn", alpha=0, vmin=0, vmax=255,
                          interpolation="nearest")
    preview = kanan.imshow(alpha, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    kiri.set_title("Gambar di sini")
    kanan.set_title("Alpha acuan")
    for ax in (kiri, kanan):
        ax.axis("off")
    nilai, radius, terakhir = 255, 5, None
    undo = []
    status = fig.suptitle("")
    fig.text(0.5, 0.06, "0 / 1 / 2 / 3 / 4 = hitam sampai putih     [ ] = ukuran kuas"
             "     U = urungkan     Enter = simpan", ha="center")

    def tampil(pesan=""):
        lapisan.set_data(alpha)
        lapisan.set_alpha(alpha / 650)
        preview.set_data(alpha)
        status.set_text(f"IMG_{nomor}     Nilai {nilai}     Radius {radius} px    {pesan}")
        fig.canvas.draw_idle()

    def lukis(e):
        nonlocal terakhir
        if e.name == "button_release_event" or e.inaxes != kiri:
            terakhir = None
            return
        if e.name == "button_press_event" and e.button == 1:
            undo.append(alpha.copy())
            terakhir = (round(e.xdata), round(e.ydata))
        if terakhir is not None:
            titik = (round(e.xdata), round(e.ydata))
            cv2.line(alpha, terakhir, titik, nilai, radius*2-1)
            terakhir = titik
            tampil()

    def tombol(e):
        nonlocal nilai, radius
        if e.key in list("01234"):
            nilai = [0, 64, 128, 192, 255][int(e.key)]
        elif e.key in ("[", "]"):
            radius = max(1, min(40, radius + (1 if e.key == "]" else -1)))
        elif e.key == "u" and undo:
            alpha[:] = undo.pop()
        elif e.key == "enter":
            if alpha.min() != 0 or alpha.max() != 255:
                tampil("Perlu hitam dan putih.")
                return
            Image.fromarray(alpha).save(tujuan)
            tampil("Tersimpan")
            return
        tampil()

    for event in ("button_press_event", "motion_notify_event", "button_release_event"):
        fig.canvas.mpl_connect(event, lukis)
    fig.canvas.mpl_connect("key_press_event", tombol)
    tampil()
    plt.show()
