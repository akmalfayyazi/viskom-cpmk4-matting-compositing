"""Eksperimen Track M dan demo satu foto. Jalankan python run_all.py --help."""
import argparse
import csv
import random
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from pymatting import estimate_alpha_cf, estimate_foreground_ml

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

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data/raw"
SEED = 45
METODE = ["Alpha", "Poisson", "Alpha + Lab", "Poisson + Lab"]
# nama, FG, BG, kotak tujuan (x,y,lebar,tinggi), pusat zoom
KASUS = [
    ("botol_meja", 4025, 4033, (258,365,102,245), (310,401)),
    ("botol_teras", 4025, 4061, (293,305,93,212), (338,510)),
    ("tas_teras", 4027, 4061, (205,205,263,330), (322,527)),
    ("sapu", 4036, 4038, (60,273,469,527), (456,445)),
    ("kain", 4064, 4034, (190,437,133,363), (293,531)),
    ("sandal", 4030, 4067, (137,247,344,286), (272,360)),
]


def baca(path, abu=False):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert("L" if abu else "RGB")


def foto(nomor, folder="foto"):
    files = list((RAW / folder).glob(f"IMG_{nomor}.*"))
    if len(files) != 1:
        raise ValueError(f"Periksa data/raw/{folder}/IMG_{nomor} (perlu satu foto)")
    return np.asarray(baca(files[0]).resize((600, 800), Image.Resampling.LANCZOS))


def simpan(path, array):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(array).save(path, quality=95)


def tabel(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def byte(im):
    return np.rint(255 * np.clip(im, 0, 1)).astype(np.uint8)


def ekstrak(rgb, tri):
    if not all(np.any(tri == t) for t in (0, 255)):
        raise ValueError("Trimap perlu area hitam dan putih. Coba perkecil --radius.")
    img = rgb / 255.0
    # PyMatting memakai 0 = BG, 1 = FG dan nilai di antaranya = unknown.
    alpha = estimate_alpha_cf(img, tri / 255.0)
    fg = estimate_foreground_ml(img, alpha)
    return fg.astype(np.float32), alpha.astype(np.float32)


def tempatkan(fg, alpha, bg, kotak):
    x, y, w, h = kotak
    if min(x, y) < 0 or min(w, h) < 5 or x+w > bg.shape[1] or y+h > bg.shape[0]:
        raise ValueError("Kotak objek harus masuk di latar dan minimal 5 x 5 piksel.")
    u, v, lebar, tinggi = cv2.boundingRect((alpha > 0.05).astype(np.uint8))
    hasil = np.zeros_like(bg, dtype=np.float32)
    matte = np.zeros(bg.shape[:2], np.float32)
    src = np.s_[v:v+tinggi, u:u+lebar]
    dst = np.s_[y:y+h, x:x+w]
    hasil[dst] = cv2.resize(fg[src], (w, h), interpolation=cv2.INTER_AREA)
    matte[dst] = cv2.resize(alpha[src], (w, h), interpolation=cv2.INTER_AREA)
    # Perpanjang warna ke luar objek supaya feathering tidak mengambil warna hitam.
    tepi = (matte > 0.01).astype(np.uint8)
    if not tepi.any():
        raise ValueError("Objek terlalu kecil setelah diubah ukurannya.")
    _, label = cv2.distanceTransformWithLabels(1-tepi, cv2.DIST_L2, 5,
                                              labelType=cv2.DIST_LABEL_PIXEL)
    warna = np.zeros((label.max()+1, 3), np.float32)
    warna[label[tepi == 1]] = hasil[tepi == 1]
    return warna[label], matte


def harmonisasi(fg, bg, alpha):
    objek, latar = alpha >= 0.95, alpha <= 0.01
    if not objek.any() or not latar.any():
        raise ValueError("Perlu area objek dan latar yang jelas untuk statistik Lab.")
    lab = cv2.cvtColor(fg, cv2.COLOR_RGB2Lab)
    target = cv2.cvtColor(bg, cv2.COLOR_RGB2Lab)[latar]
    mu, std = target.mean(0, dtype=np.float64), target.std(0, dtype=np.float64)
    awal = lab[objek]
    baru = (lab - awal.mean(0)) * (std / np.maximum(awal.std(0), 1e-6)) + mu
    rgb = cv2.cvtColor(baru.astype(np.float32), cv2.COLOR_Lab2RGB).clip(0, 1)
    # Ukur lagi setelah konversi supaya efek pembatasan gamut ikut dihitung.
    akhir = cv2.cvtColor(rgb, cv2.COLOR_RGB2Lab)[objek]
    rows = []
    for tahap, sampel in [("sebelum", awal), ("sesudah", akhir)]:
        for i, kanal in enumerate("Lab"):
            m, s = sampel[:, i].mean(), sampel[:, i].std()
            rows.append(dict(tahap=tahap, kanal=kanal, mean_fg=m, mean_bg=mu[i],
                             std_fg=s, std_bg=std[i], delta_mean=abs(m-mu[i]),
                             delta_std=abs(s-std[i])))
    return rgb, rows


def feather(fg, bg, alpha, sigma):
    a = cv2.GaussianBlur(alpha, (0, 0), sigma) if sigma else alpha
    a = a[:, :, None]
    return byte(a * fg + (1 - a) * bg)


def poisson(fg, bg, alpha):
    mask = (alpha >= 0.5).astype(np.uint8) * 255
    # NORMAL_CLONE memusatkan bounding box mask, bukan seluruh kanvas.
    mask[[0, -1], :] = 0
    mask[:, [0, -1]] = 0
    x, y, w, h = cv2.boundingRect(mask)
    if min(w, h) < 5:
        raise ValueError("Mask terlalu kecil untuk Poisson.")
    pusat = (x + w//2, y + h//2)
    bgr = cv2.seamlessClone(cv2.cvtColor(byte(fg), cv2.COLOR_RGB2BGR),
                            cv2.cvtColor(byte(bg), cv2.COLOR_RGB2BGR),
                            mask, pusat, cv2.NORMAL_CLONE)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def komposit(objek, latar, kotak, sigma):
    bg = latar.astype(np.float32) / 255
    fg, alpha = tempatkan(*objek, bg, kotak)
    cocok, warna = harmonisasi(fg, bg, alpha)
    hasil = [feather(fg, bg, alpha, sigma), poisson(fg, bg, alpha),
             feather(cocok, bg, alpha, sigma), poisson(cocok, bg, alpha)]
    return hasil, warna, (fg, bg, alpha)


def panel(judul, gambar, w, h):
    blok = []
    for label, im in zip(judul, gambar):
        kotak = np.full((h+42, w+4, 3), 248, np.uint8)
        if im.ndim == 2:
            im = cv2.cvtColor(im, cv2.COLOR_GRAY2RGB)
        kotak[40:40+h, 2:w+2] = cv2.resize(im, (w,h), interpolation=cv2.INTER_AREA)
        cv2.putText(kotak, label, (10,27), cv2.FONT_HERSHEY_SIMPLEX, 0.66,
                    (22,43,56), 2, cv2.LINE_AA)
        blok.append(kotak)
    return np.hstack(blok)


def grid(out, nama, asal, bg, hasil, pusat, ref=None):
    labels = ["Sumber", "Latar", *METODE]
    images = [asal, bg, *hasil]
    if ref is not None:
        labels.append("Acuan")
        images.append(ref)
    x, y = pusat
    x, y = np.clip(x, 100, 500), np.clip(y, 100, 700)
    zoom = [im[y-100:y+100, x-100:x+100] for im in images[1:]]
    lokasi = bg.copy()
    cv2.rectangle(lokasi, (x-100, y-100), (x+99, y+99), (255,60,20), 3)
    atas = panel(labels, images, 300, 400)
    lokasi = cv2.copyMakeBorder(lokasi, 0, 0, 100, 100, cv2.BORDER_CONSTANT, value=(248,)*3)
    bawah = panel(["Lokasi zoom", *labels[1:]], [lokasi, *zoom], 300, 300)
    simpan(out / "grid" / f"{nama}.png", np.vstack([atas,bawah]))


def ukur_alpha(out, nomor, img, tri, alpha):
    x, y = CROP[nomor]
    area = np.s_[y:y+200, x:x+200]
    file = ROOT / f"data/alpha_{nomor}.png"
    gt = np.asarray(baca(file, True)) / 255
    if gt.shape != (200, 200):
        raise ValueError(f"{file} harus berukuran 200 x 200.")
    unknown = tri[area] == 128
    err = abs(alpha[area] - gt)
    selisih = err[unknown]
    banding = panel(["Foto", "Trimap", "Alpha CF", "Acuan", "Error unknown"],
                    [img[area], tri[area], byte(alpha[area]), byte(gt),
                     byte(err * unknown)], 300, 300)
    simpan(out / f"crop_{nomor}.png", banding)
    return dict(foto=nomor, sumber="PNG",
                n_unknown=selisih.size, SAD=selisih.sum(),
                SAD_per_1000=selisih.sum()/1000, MSE=(selisih**2).mean())


def evaluasi(out, hasil, bahan, ref, sigma):
    import lpips
    import torch
    from matplotlib.figure import Figure
    from skimage.metrics import structural_similarity, peak_signal_noise_ratio

    torch.manual_seed(SEED)
    model = lpips.LPIPS(net="squeeze", verbose=False).eval()

    def tensor(im):
        return torch.tensor(im).permute(2,0,1).unsqueeze(0).float() / 127.5 - 1

    @torch.inference_mode()
    def ukur(im, gt):
        return dict(PSNR=peak_signal_noise_ratio(gt, im, data_range=255),
                    SSIM=structural_similarity(gt, im, channel_axis=2, data_range=255),
                    LPIPS=model(tensor(im), tensor(gt)).item())

    area = np.s_[335:640, 228:390]
    rows = []
    for nama, im in zip(METODE, hasil):
        rows.append(dict(metode=nama, area="penuh", sigma=sigma if "Alpha" in nama else "",
                         **ukur(im, ref)))
        rows.append(dict(metode=nama, area="lokal", sigma=sigma if "Alpha" in nama else "",
                         **ukur(im[area], ref[area])))
    tabel(out / "komposit.csv", rows)
    nilai = [0, 1, 3, 7]
    uji = [dict(sigma=s, **ukur(feather(*bahan, s)[area], ref[area])) for s in nilai]
    tabel(out / "ablation.csv", uji)
    fig = Figure(figsize=(11, 3.6), layout="constrained")
    for ax, nama in zip(fig.subplots(1, 3), ["PSNR", "SSIM", "LPIPS"]):
        ax.plot(nilai, [r[nama] for r in uji], "o-", color="#116960", lw=2)
        ax.set(title=nama + (" (dB)" if nama == "PSNR" else ""),
               xlabel="Sigma Gaussian (px)", xticks=nilai)
        ax.grid(alpha=0.25)
        ax.ticklabel_format(useOffset=False, axis="y")
    fig.suptitle("Feathering pada botol di meja  |  Area lokal")
    fig.savefig(out / "ablation.png", dpi=150)


def rekap(file, kunci, out):
    with file.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    jumlah = []
    if not rows:
        raise ValueError("CSV belum berisi respons.")
    for nomor, kasus in enumerate(kunci, 1):
        nama = kasus["kasus"]
        awalan = (f"Set {nomor} - ", f"ID {nomor:02d} ")
        kolom = next((h for h in rows[0] if h.strip().startswith(awalan)), nama)
        suara = [(r.get(kolom) or "").strip().upper() for r in rows]
        if any(s not in list("ABCD") for s in suara):
            raise ValueError(f"Periksa kolom {nama}. Setiap jawaban harus A, B, C, atau D.")
        jumlah.append({"kasus": nama, "n": len(rows),
                       **{kasus[s]: suara.count(s) for s in "ABCD"}})
    tabel(out / "suara.csv", jumlah)
    print(f"{len(rows)} respons." + (" Minimal 5 diperlukan." if len(rows) < 5 else ""))


def eksperimen(out, sigma, respons):
    rng = random.Random(SEED)
    data, bukti = {}, []
    for n, p in PASANGAN.items():
        data[n] = foto(n)
        frame = baca(next((RAW / "pendamping").glob(f"IMG_{p}.*")))
        frame = ImageOps.pad(frame, (300,400), color="#eeeeee")
        bukti.append(panel([str(n), str(p)], [data[n], np.asarray(frame)], 300, 400))
    simpan(out / "pasangan.jpg", np.vstack([np.hstack(bukti[i:i+2]) for i in range(0,10,2)]))

    # Empat titik di meja dan benda yang diam, dari 4033 ke bidang gambar 4032.
    src = np.float32([[81,410],[159,748],[456,478],[428,322]])
    dst = np.float32([[68,389],[151,752],[463,463],[435,297]])
    data[4033] = cv2.warpPerspective(foto(4033, "latar"),
                                    cv2.getPerspectiveTransform(src,dst), (600,800))
    cache, alpha_rows, lab_rows, kunci = {}, [], [], []
    for nama, n, latar, kotak, pusat in KASUS:
        print("Memproses", nama, flush=True)
        if n not in cache:
            tri = trimap(n)
            cache[n] = ekstrak(data[n], tri)
            alpha = cache[n][1]
            simpan(out / "trimap" / f"{n}.png", tri)
            simpan(out / "alpha" / f"{n}.png", byte(alpha))
            if n in CROP:
                alpha_rows.append(ukur_alpha(out, n, data[n], tri, alpha))
        hasil, warna, bahan = komposit(cache[n], data[latar], kotak, sigma)
        lab_rows.extend(dict(kasus=nama, **r) for r in warna)
        ref = data[4032] if latar == 4033 else None
        grid(out, nama, data[n], data[latar], hasil, pusat, ref)
        if ref is not None:
            evaluasi(out, hasil, bahan, ref, sigma)

        urut = rng.sample(range(4), 4)
        kunci.append(dict(kasus=nama, **dict(zip("ABCD", [METODE[i] for i in urut]))))
        for opsi, j in zip("ABCD", urut):
            simpan(out / "survei" / nama / f"{opsi}.jpg", hasil[j])
        kartu = [panel("ABCD"[i:i+2], [hasil[j] for j in urut[i:i+2]], 480,640)
                 for i in (0,2)]
        simpan(out / "survei" / f"{nama}.jpg", np.vstack(kartu))
    tabel(out / "kunci.csv", kunci)
    tabel(out / "alpha.csv", alpha_rows)
    tabel(out / "lab.csv", lab_rows)
    rekap(respons or ROOT / "data/respons.csv", kunci, out)


def demo(args, out):
    img = baca(args.image)
    mask = baca(args.mask, True)
    img.thumbnail((1000,1000), Image.Resampling.LANCZOS)
    nilai = np.array(mask.resize(img.size, Image.Resampling.NEAREST))
    # Mask biner yang dihaluskan bisa punya beberapa piksel abu-abu.
    if args.trimap or np.mean(abs(nilai.astype(int) - 128) <= 8) >= 0.002:
        tri = np.where(nilai < 33, 0, np.where(nilai > 222, 255, 128)).astype(np.uint8)
    else:
        tri = pita((nilai >= 128).astype(np.uint8)*255, args.radius)
    objek = ekstrak(np.asarray(img), tri)
    if args.background:
        bg = baca(args.background)
    else:
        bg = baca(next((RAW / "foto").glob("IMG_4061.*")))
    bg.thumbnail((1000,1000), Image.Resampling.LANCZOS)
    w, h = bg.size
    _, _, a, b = cv2.boundingRect((objek[1] > 0.05).astype(np.uint8))
    skala = min(w/a, h/b) * 0.7
    lebar, tinggi = int(a*skala), int(b*skala)
    kotak = args.box or ((w-lebar)//2, (h-tinggi)//2, lebar, tinggi)
    hasil, warna, _ = komposit(objek, np.asarray(bg), kotak, args.sigma)
    simpan(out / "trimap.png", tri)
    simpan(out / "alpha.png", byte(objek[1]))
    for nama, im in zip(["alpha_blend", "poisson", "alpha_lab", "poisson_lab"], hasil):
        simpan(out / f"{nama}.png", im)
    simpan(out / "perbandingan.png", panel(METODE, hasil, 360, round(360*h/w)))
    tabel(out / "lab.csv", warna)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trimap", action="store_true", help="Paksa mask dibaca sebagai trimap")
    p.add_argument("--image", type=Path, help="Foto objek baru untuk demo")
    p.add_argument("--mask", type=Path, help="Mask biner atau trimap 0/128/255")
    p.add_argument("--background", type=Path, help="Latar demo")
    p.add_argument("--box", type=int, nargs=4, metavar=("X","Y","W","H"))
    p.add_argument("--radius", type=int, default=6, help="Radius pita pada mask biner")
    p.add_argument("--sigma", type=float, default=1, help="Sigma Gaussian dalam piksel")
    p.add_argument("--responses", type=Path, help="CSV hasil Google Form")
    p.add_argument("--out", type=Path, help="Folder keluaran")
    args = p.parse_args()
    if bool(args.image) != bool(args.mask) or ((args.background or args.box or args.trimap) and not args.image):
        p.error("Demo perlu --image dan --mask sekaligus.")
    if args.responses and args.image:
        p.error("Rekap survei hanya untuk eksperimen.")
    if args.radius < 1 or not np.isfinite(args.sigma) or args.sigma < 0:
        p.error("Gunakan radius positif dan sigma >= 0.")
    cv2.setNumThreads(1)
    cv2.setRNGSeed(SEED)
    np.random.seed(SEED)
    out = args.out or ROOT / ("demo" if args.image else "hasil")
    if args.image:
        demo(args, out)
    else:
        eksperimen(out, args.sigma, args.responses)
    print("Hasil tersimpan di", out)


if __name__ == "__main__":
    main()
