GOLONGAN = ("A", "B", "AB", "O")
ML_KANTONG = 350
BATAS_STOK = 5

COCOK = {
    "A": {"A", "O"},
    "B": {"B", "O"},
    "AB": {"A", "B", "AB", "O"},
    "O": {"O"},
}

KUESIONER = (
    ("Apakah merasa sehat hari ini?", "T", "Kurang sehat hari ini"),
    ("Apakah tidur cukup (>= 5 jam)?", "T", "Kurang tidur"),
    ("Apakah demam/flu/batuk dalam 7 hari terakhir?", "Y", "Gejala infeksi"),
    ("Apakah minum obat/antibiotik dalam 7 hari terakhir?", "Y", "Konsumsi obat"),
    ("Apakah vaksinasi dalam 4 minggu terakhir?", "Y", "Baru vaksinasi"),
    ("Apakah operasi besar dalam 6 bulan terakhir?", "Y", "Baru operasi besar"),
    ("Apakah transfusi dalam 12 bulan terakhir?", "Y", "Riwayat transfusi"),
    ("Apakah ada perilaku berisiko HIV dalam 12 bulan terakhir?", "Y", "Perilaku berisiko"),
    ("Apakah pernah HIV/hepatitis B-C/sifilis?", "Y", "Penyakit menular darah"),
    ("Apakah memiliki kanker/jantung/epilepsi/hemofilia?", "Y", "Penyakit kronis berat"),
)

KUESIONER_P = (
    ("Apakah sedang hamil atau menyusui?", "Y", "Sedang hamil/menyusui"),
    ("Apakah sedang haid?", "Y", "Sedang haid"),
)

db = {"donor": {}, "kantong": [], "petugas": None}


def login():
    print("\n--- Login Petugas PMI ---")
    for kesempatan in range(3):
        try:
            username = input("Username : ")
            password = input("Password : ")
        except EOFError:
            print("  [!] Input login tidak valid.Silahkan masukkan data yang benar.")
            return False

        if username == "petugas" and password == "123":
            db["petugas"] = username
            print("  [OK] Login berhasil. Selamat datang!")
            return True
        print(f"  [X] Login gagal. Sisa kesempatan: {2 - kesempatan}")
    return False


def registrasi_donor():
    print("\n--- Registrasi Pendonor Baru ---")
    while True:
        nik = input("NIK (16 digit)      : ").strip()
        if len(nik) == 16 and nik.isdigit():
            break
        print("  [!] NIK harus 16 digit angka.")

    if any(data["nik"] == nik for data in db["donor"].values()):
        print("  [!] NIK sudah terdaftar.")
        return

    while True:
        nama = input("Nama lengkap        : ").strip()
        if len(nama) >= 3:
            break
        print("  [!] Nama minimal 3 huruf.")

    umur = minta_angka("Umur                : ", 1, 120, int)
    if not (17 <= umur <= 60):
        print(f"  [X] Umur {umur} tahun tidak memenuhi syarat (17-60 tahun).")
        return

    jk = minta_pilihan("Jenis kelamin (L/P) : ", ("L", "P"))
    gol = minta_pilihan("Golongan darah      : ", GOLONGAN)

    id_baru = f"D{len(db['donor']) + 1:04d}"
    db["donor"][id_baru] = {
        "nik": nik,
        "nama": nama,
        "umur": umur,
        "jk": jk,
        "gol": gol,
        "lolos": False,
        "sudah_donor": False,
    }
    print(f"  [OK] Pendaftaran berhasil. ID Pendonor: {id_baru}")


def proses_donor():
    if not db["donor"]:
        print("\n  [!] Belum ada pendonor terdaftar.")
        return

    kata_cari = input("\nMasukkan ID Pendonor atau NIK: ").strip().upper()
    id_donor = next(
        (id_d for id_d, data in db["donor"].items() if kata_cari in (id_d.upper(), data["nik"])),
        None,
    )
    if not id_donor:
        print("  [!] Pendonor tidak ditemukan.")
        return

    donor = db["donor"][id_donor]
    print(f"\n--- Proses Seleksi & Donor: {id_donor} ({donor['nama']} | Gol. {donor['gol']}) ---")

    if donor["sudah_donor"]:
        print("  [X] Pendonor sudah menyelesaikan donor pada sesi ini.")
        return

    berat_badan = minta_angka("Berat badan (kg)    : ", 20.0, 200.0, float)
    hemoglobin = minta_angka("Hemoglobin (g/dL)   : ", 3.0, 25.0, float)
    tensi_atas = minta_angka("Tensi sistolik      : ", 50, 250, int)
    tensi_bawah = minta_angka("Tensi diastolik     : ", 30, 150, int)

    tensi_layak = (90 <= tensi_atas <= 160) and (60 <= tensi_bawah <= 100)
    layak_fisik = (berat_badan >= 45.0) and (12.5 <= hemoglobin <= 17.0) and tensi_layak
    cetak_tabel(
        "HASIL PEMERIKSAAN FISIK",
        ["Pemeriksaan", "Hasil", "Keterangan"],
        [
            ["Berat badan", f"{berat_badan} kg", "Layak" if berat_badan >= 45.0 else "Minimal 45 kg"],
            ["Hemoglobin", f"{hemoglobin} g/dL", "Layak" if 12.5 <= hemoglobin <= 17.0 else "Syarat 12.5-17.0 g/dL"],
            ["Tensi darah", f"{tensi_atas}/{tensi_bawah}", "Layak" if tensi_layak else "Di luar batas layak"],
        ],
    )
    if not layak_fisik:
        donor["lolos"] = False
        print("  [X] Pemeriksaan fisik belum memenuhi syarat. Proses dihentikan.")
        return

    daftar_pertanyaan = KUESIONER + (KUESIONER_P if donor["jk"] == "P" else ())
    print("\n--- Kuesioner Kesehatan (jawab Y/T) ---")
    for nomor, (pertanyaan, jawaban_tolak, alasan) in enumerate(daftar_pertanyaan, start=1):
        jawaban = minta_pilihan(f"  {nomor}. {pertanyaan} (Y/T): ", ("Y", "T"))
        if jawaban == jawaban_tolak:
            donor["lolos"] = False
            print(f"  [X] Kuesioner no. {nomor} tidak terpenuhi ({alasan}).")
            print("  [X] Pendonor otomatis tidak ditampilkan di Daftar Pendonor.")
            return

    if minta_pilihan(f"  Semua syarat terpenuhi. Ambil darah {ML_KANTONG} ml? (Y/T): ", ("Y", "T")) == "T":
        donor["lolos"] = False
        print("  [!] Seleksi belum selesai. Pendonor belum masuk Daftar Pendonor.")
        return

    id_kantong = f"K{len(db['kantong']) + 1:04d}"
    db["kantong"].append({
        "id": id_kantong,
        "gol": donor["gol"],
        "donor": id_donor,
        "status": "TERSEDIA",
    })
    donor["lolos"] = True
    donor["sudah_donor"] = True
    print(f"  [OK] Donor berhasil! Kantong {id_kantong} ({donor['gol']}, {ML_KANTONG} ml) masuk stok.")


def daftar_pendonor():
    filter_gol = input("\nFilter golongan darah A/B/AB/O (kosongkan untuk semua): ").strip().upper()
    baris_donor = []
    for id_donor, data in db["donor"].items():
        if not data["lolos"] or not data["sudah_donor"]:
            continue
        if filter_gol and data["gol"] != filter_gol:
            continue
        nik_disensor = data["nik"][:4] + "********" + data["nik"][-4:]
        baris_donor.append([
            id_donor,
            data["nama"],
            nik_disensor,
            data["umur"],
            data["gol"],
            "Lolos seleksi",
        ])

    cetak_tabel(
        "DAFTAR PENDONOR LOLOS SELEKSI",
        ["ID", "Nama", "NIK", "Umur", "Gol", "Status"],
        baris_donor,
    )


def lihat_stok():
    jumlah_per_gol = {gol: 0 for gol in GOLONGAN}
    for kantong in db["kantong"]:
        if kantong["status"] == "TERSEDIA":
            jumlah_per_gol[kantong["gol"]] += 1

    baris_stok = []
    for gol, jumlah in jumlah_per_gol.items():
        if jumlah == 0:
            status_stok = "Kosong"
        elif jumlah < BATAS_STOK:
            status_stok = "Menipis"
        else:
            status_stok = "Aman"
        baris_stok.append([gol, jumlah, f"{jumlah * ML_KANTONG} ml", status_stok])

    cetak_tabel("STOK DARAH TERSEDIA", ["Golongan", "Kantong", "Volume", "Status"], baris_stok)
    total_kantong = sum(jumlah_per_gol.values())
    total_liter = (total_kantong * ML_KANTONG) / 1000
    print(f"  Total stok: {total_kantong} kantong ({total_liter:.2f} liter)")


def cek_kecocokan():
    gol_pasien = minta_pilihan("\nGolongan darah pasien: ", GOLONGAN)
    cocok = sorted(COCOK[gol_pasien])
    tersedia = sorted({kantong["gol"] for kantong in db["kantong"] if kantong["status"] == "TERSEDIA"})
    kosong = sorted(set(cocok) - set(tersedia))

    cetak_tabel(
        f"KECOCOKAN GOLONGAN DARAH PASIEN {gol_pasien}",
        ["Keterangan", "Golongan Darah"],
        [
            ["Cocok secara medis", ", ".join(cocok)],
            ["Stok tersedia saat ini", ", ".join(tersedia) if tersedia else "Tidak ada"],
            ["Cocok tapi stok kosong", ", ".join(kosong) if kosong else "Tidak ada"],
        ],
    )


def permintaan_darah():
    nama_pasien = input("\nNama pasien / RS: ").strip() or "Pasien RS"
    gol_pasien = minta_pilihan("Golongan darah pasien: ", GOLONGAN)
    jumlah_butuh = minta_angka("Jumlah kantong dibutuhkan: ", 1, 50, int)

    kantong_cocok = [
        kantong for kantong in db["kantong"]
        if kantong["status"] == "TERSEDIA" and kantong["gol"] in COCOK[gol_pasien]
    ]
    kantong_diambil = kantong_cocok[:jumlah_butuh]

    if not kantong_diambil:
        print("  [X] Tidak ada kantong darah yang cocok dan tersedia.")
        return

    cetak_tabel(
        "KANTONG DARAH DISIAPKAN",
        ["ID Kantong", "Golongan", "Status Awal"],
        [[kantong["id"], kantong["gol"], kantong["status"]] for kantong in kantong_diambil],
    )
    if len(kantong_diambil) < jumlah_butuh:
        sisa_kurang = jumlah_butuh - len(kantong_diambil)
        print(f"  [!] Stok hanya mencukupi {len(kantong_diambil)} dari {jumlah_butuh} kantong (kurang {sisa_kurang}).")

    if minta_pilihan("  Keluarkan kantong darah sekarang? (Y/T): ", ("Y", "T")) == "Y":
        for kantong in kantong_diambil:
            kantong["status"] = "TERPAKAI"
        print("  [OK] Pengeluaran kantong darah berhasil dicatat.")


def laporan_ringkas():
    total_donor_lolos = sum(
        1 for data in db["donor"].values() if data["lolos"] and data["sudah_donor"]
    )
    total_kantong = len(db["kantong"])
    total_ml = total_kantong * ML_KANTONG
    kantong_terpakai = sum(1 for kantong in db["kantong"] if kantong["status"] == "TERPAKAI")
    ml_terpakai = kantong_terpakai * ML_KANTONG

    cetak_tabel(
        "RINGKASAN LAPORAN",
        ["Indikator", "Keterangan"],
        [
            ["Pendonor lolos seleksi", total_donor_lolos],
            ["Total kantong tercatat", total_kantong],
            ["Permintaan darah keluar", f"{kantong_terpakai} kantong ({ml_terpakai} ml)"],
            ["Total volume darah", f"{total_ml} ml ({total_ml / 1000:.2f} liter)"],
        ],
    )


def minta_angka(pesan, batas_bawah, batas_atas, tipe=int):
    while True:
        try:
            teks_angka = input(pesan).strip().replace(",", ".")
            angka = tipe(teks_angka)
            if batas_bawah <= angka <= batas_atas:
                return angka
            print(f"  [!] Masukkan angka antara {batas_bawah} sampai {batas_atas}.")
        except ValueError:
            print("  [!] Input harus berupa angka.")


def minta_pilihan(pesan, daftar_opsi):
    opsi_valid = tuple(item.upper() for item in daftar_opsi)
    while True:
        pilihan = input(pesan).strip().upper()
        if pilihan in opsi_valid:
            return pilihan
        print("  [!] Pilihan tidak valid. Pilih:", ", ".join(opsi_valid))


def cetak_tabel(judul, header, baris):
    print(f"\n=== {judul} ===")
    if not baris:
        print("  Belum ada pendonor yang memenuhi syarat dan lolos seleksi.")
        return

    lebar = []
    for i in range(len(header)):
        maks = len(str(header[i]))
        for r in baris:
            panjang = len(str(r[i]))
            if panjang > maks:
                maks = panjang
        lebar.append(maks)

    garis = "-" * (sum(lebar) + 3 * len(lebar) + 1)
    print(garis)
    print("| " + " | ".join(f"{str(header[i]):<{lebar[i]}}" for i in range(len(header))) + " |")
    print(garis)
    for r in baris:
        print("| " + " | ".join(f"{str(r[i]):<{lebar[i]}}" for i in range(len(r))) + " |")
    print(garis)


MENU = (
    ("Registrasi pendonor baru", registrasi_donor),
    ("Proses donor darah", proses_donor),
    ("Daftar semua pendonor", daftar_pendonor),
    ("Lihat stok darah", lihat_stok),
    ("Cek kecocokan golongan darah", cek_kecocokan),
    ("Permintaan darah rumah sakit", permintaan_darah),
    ("Laporan ringkas", laporan_ringkas),
)


def main():
    print("=" * 52)
    print("   SISTEM MANAJEMEN DONOR DARAH PMI RS MANDALIKA")
    print("=" * 52)
    if not login():
        print("  [!] Program dihentikan karena gagal login.")
        return

    while True:
        print("\n" + "=" * 45)
        print("   MENU UTAMA")
        print("=" * 45)
        for nomor_menu, (nama_menu, _) in enumerate(MENU, start=1):
            print(f"{nomor_menu}. {nama_menu}")
        print("0. Keluar")
        print("=" * 45)

        pilihan_menu = minta_angka("Pilih menu: ", 0, len(MENU), int)
        if pilihan_menu == 0:
            print("  Terima kasih! Kamu bukti kalau masih ada yang ikhlas berkorban tanpa harus jadi pejabat dulu.")
            break
        MENU[pilihan_menu - 1][1]()


main()