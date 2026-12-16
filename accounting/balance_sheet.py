from decimal import Decimal


def buat_neraca(buku_besar, laporan_laba_rugi):
    aset = []
    liabilitas = []
    ekuitas = []

    total_aset = Decimal("0")
    total_liabilitas = Decimal("0")
    total_ekuitas = Decimal("0")

    for kode, akun in buku_besar.items():
        kategori = akun["kategori"]
        saldo = Decimal(str(akun["saldo_akhir"]))
        saldo_normal = akun["saldo_normal"]

        if kategori not in ("aset", "liabilitas", "ekuitas"):
            continue

        if kategori == "aset":
            nilai = saldo if saldo_normal == "debit" else -saldo

            aset.append({
                "kode_akun": kode,
                "nama_akun": akun["nama_akun"],
                "jumlah": nilai,
            })
            total_aset += nilai

        elif kategori == "liabilitas":
            nilai = saldo if saldo_normal == "kredit" else -saldo

            liabilitas.append({
                "kode_akun": kode,
                "nama_akun": akun["nama_akun"],
                "jumlah": nilai,
            })
            total_liabilitas += nilai

        elif kategori == "ekuitas":
            nilai = saldo if saldo_normal == "kredit" else -saldo

            ekuitas.append({
                "kode_akun": kode,
                "nama_akun": akun["nama_akun"],
                "jumlah": nilai,
            })
            total_ekuitas += nilai

    laba_bersih = Decimal(
        str(laporan_laba_rugi["laba_bersih"])
    )

    total_ekuitas += laba_bersih

    selisih = total_aset - (total_liabilitas + total_ekuitas)

    return {
        "aset": aset,
        "liabilitas": liabilitas,
        "ekuitas": ekuitas,
        "laba_bersih": laba_bersih,
        "total_aset": total_aset,
        "total_liabilitas": total_liabilitas,
        "total_ekuitas": total_ekuitas,
        "total_liabilitas_ekuitas": total_liabilitas + total_ekuitas,
        "selisih": selisih,
        "seimbang": selisih == 0,
    }


def tampilkan_neraca(neraca):
    print("=" * 60)
    print("LAPORAN POSISI KEUANGAN (NERACA)")
    print("=" * 60)

    print("\nASET")
    for akun in neraca["aset"]:
        print(
            f"{akun['kode_akun']} - {akun['nama_akun']}: "
            f"Rp{akun['jumlah']:,.2f}"
        )

    print(f"Total Aset: Rp{neraca['total_aset']:,.2f}")

    print("\nLIABILITAS")
    for akun in neraca["liabilitas"]:
        print(
            f"{akun['kode_akun']} - {akun['nama_akun']}: "
            f"Rp{akun['jumlah']:,.2f}"
        )

    print(f"Total Liabilitas: Rp{neraca['total_liabilitas']:,.2f}")

    print("\nEKUITAS")
    for akun in neraca["ekuitas"]:
        print(
            f"{akun['kode_akun']} - {akun['nama_akun']}: "
            f"Rp{akun['jumlah']:,.2f}"
        )

    print(f"Laba Bersih Periode Berjalan: Rp{neraca['laba_bersih']:,.2f}")
    print(f"Total Ekuitas: Rp{neraca['total_ekuitas']:,.2f}")

    print("-" * 60)
    print(f"Total Aset: Rp{neraca['total_aset']:,.2f}")
    print(
        "Total Liabilitas + Ekuitas: "
        f"Rp{neraca['total_liabilitas_ekuitas']:,.2f}"
    )
    print(f"Selisih: Rp{neraca['selisih']:,.2f}")
    print(
        "Status: "
        f"{'SEIMBANG' if neraca['seimbang'] else 'TIDAK SEIMBANG'}"
    )
    print("=" * 60)