from decimal import Decimal


def buat_laporan_laba_rugi(buku_besar):
    pendapatan = []
    beban = []

    total_pendapatan = Decimal("0")
    total_beban = Decimal("0")

    for kode, akun in buku_besar.items():
        kategori = akun["kategori"]
        saldo = Decimal(str(akun["saldo_akhir"]))
        saldo_normal = akun["saldo_normal"]

        if kategori == "pendapatan":
            nilai = (
                saldo if saldo_normal == "kredit"
                else -saldo
            )

            if nilai != 0:
                pendapatan.append({
                    "kode_akun": kode,
                    "nama_akun": akun["nama_akun"],
                    "jumlah": nilai,
                })
                total_pendapatan += nilai

        elif kategori == "beban":
            nilai = (
                saldo if saldo_normal == "debit"
                else -saldo
            )

            if nilai != 0:
                beban.append({
                    "kode_akun": kode,
                    "nama_akun": akun["nama_akun"],
                    "jumlah": nilai,
                })
                total_beban += nilai

    laba_bersih = total_pendapatan - total_beban

    return {
        "pendapatan": pendapatan,
        "beban": beban,
        "total_pendapatan": total_pendapatan,
        "total_beban": total_beban,
        "laba_bersih": laba_bersih,
        "status": "Laba" if laba_bersih >= 0 else "Rugi",
    }


def tampilkan_laba_rugi(laporan):
    print("=" * 55)
    print("LAPORAN LABA RUGI")
    print("=" * 55)

    print("\nPENDAPATAN")

    for akun in laporan["pendapatan"]:
        print(
            f"{akun['kode_akun']} - {akun['nama_akun']}: "
            f"Rp{akun['jumlah']:,.2f}"
        )

    print(f"Total Pendapatan: Rp{laporan['total_pendapatan']:,.2f}")

    print("\nBEBAN")

    for akun in laporan["beban"]:
        print(
            f"{akun['kode_akun']} - {akun['nama_akun']}: "
            f"Rp{akun['jumlah']:,.2f}"
        )

    print(f"Total Beban: Rp{laporan['total_beban']:,.2f}")

    print("-" * 55)
    print(
        f"{laporan['status']}: "
        f"Rp{abs(laporan['laba_bersih']):,.2f}"
    )
    print("=" * 55)