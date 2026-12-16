from collections import defaultdict
from decimal import Decimal


def buat_buku_besar(daftar_jurnal, daftar_akun):
    hasil = {}

    akun_aktif = {
        a["kode"]: a
        for a in daftar_akun
        if a.get("aktif", False) and not a.get("header", False)
    }

    transaksi_per_akun = defaultdict(list)

    for jurnal in daftar_jurnal:
        if jurnal.get("status") != "posted":
            continue

        for baris in jurnal.get("baris", []):
            kode = str(baris["kode_akun"])

            if kode not in akun_aktif:
                raise ValueError(
                    f"Akun {kode} tidak ditemukan atau tidak aktif."
                )

            transaksi_per_akun[kode].append({
                "tanggal": jurnal["tanggal"],
                "nomor_bukti": jurnal["nomor_bukti"],
                "keterangan": jurnal["keterangan"],
                "debit": Decimal(str(baris.get("debit", 0))),
                "kredit": Decimal(str(baris.get("kredit", 0))),
            })

    for kode, akun in akun_aktif.items():
        transaksi = sorted(
            transaksi_per_akun[kode],
            key=lambda x: (x["tanggal"], x["nomor_bukti"])
        )

        saldo = Decimal("0")
        total_debit = Decimal("0")
        total_kredit = Decimal("0")
        mutasi = []

        for item in transaksi:
            debit = item["debit"]
            kredit = item["kredit"]

            total_debit += debit
            total_kredit += kredit

            if akun["saldo_normal"] == "debit":
                saldo += debit - kredit
            else:
                saldo += kredit - debit

            mutasi.append({
                **item,
                "saldo": saldo,
            })

        hasil[kode] = {
            "kode_akun": kode,
            "nama_akun": akun["nama"],
            "kategori": akun["kategori"],
            "saldo_normal": akun["saldo_normal"],
            "transaksi": mutasi,
            "total_debit": total_debit,
            "total_kredit": total_kredit,
            "saldo_akhir": saldo,
        }

    return hasil


def cari_buku_besar(buku_besar, kode_akun):
    return buku_besar.get(str(kode_akun))


def ringkasan_buku_besar(buku_besar):
    ringkasan = []

    for kode, akun in buku_besar.items():
        ringkasan.append({
            "kode_akun": kode,
            "nama_akun": akun["nama_akun"],
            "total_debit": str(akun["total_debit"]),
            "total_kredit": str(akun["total_kredit"]),
            "saldo_akhir": str(akun["saldo_akhir"]),
        })

    return ringkasan