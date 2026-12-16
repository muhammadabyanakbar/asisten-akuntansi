from decimal import Decimal


NOL = Decimal("0")


def buat_kertas_kerja(neraca_saldo, penyesuaian=None):
    penyesuaian = penyesuaian or {}

    hasil = []

    total = {
        "ns_debit": NOL,
        "ns_kredit": NOL,
        "adj_debit": NOL,
        "adj_kredit": NOL,
        "nssd_debit": NOL,
        "nssd_kredit": NOL,
        "lr_debit": NOL,
        "lr_kredit": NOL,
        "neraca_debit": NOL,
        "neraca_kredit": NOL,
    }

    for akun in neraca_saldo["akun"]:
        kode = str(akun["kode_akun"])

        ns_debit = Decimal(str(akun["debit"]))
        ns_kredit = Decimal(str(akun["kredit"]))

        adj = penyesuaian.get(kode, {})
        adj_debit = Decimal(str(adj.get("debit", 0)))
        adj_kredit = Decimal(str(adj.get("kredit", 0)))

        if adj_debit < 0 or adj_kredit < 0:
            raise ValueError("Nilai penyesuaian tidak boleh negatif.")

        if adj_debit > 0 and adj_kredit > 0:
            raise ValueError(
                f"Penyesuaian akun {kode} tidak boleh debit dan kredit sekaligus."
            )

        nssd_debit = ns_debit + adj_debit
        nssd_kredit = ns_kredit + adj_kredit

        # Saling hapus posisi debit dan kredit.
        if nssd_debit >= nssd_kredit:
            nssd_debit -= nssd_kredit
            nssd_kredit = NOL
        else:
            nssd_kredit -= nssd_debit
            nssd_debit = NOL

        kategori = akun.get("kategori", "")

        lr_debit = NOL
        lr_kredit = NOL
        neraca_debit = NOL
        neraca_kredit = NOL

        if kategori in ("pendapatan", "beban"):
            lr_debit = nssd_debit
            lr_kredit = nssd_kredit
        elif kategori in ("aset", "liabilitas", "ekuitas"):
            neraca_debit = nssd_debit
            neraca_kredit = nssd_kredit
        else:
            raise ValueError(
                f"Kategori akun tidak dikenal pada akun {kode}."
            )

        baris = {
            "kode_akun": kode,
            "nama_akun": akun["nama_akun"],
            "ns_debit": ns_debit,
            "ns_kredit": ns_kredit,
            "adj_debit": adj_debit,
            "adj_kredit": adj_kredit,
            "nssd_debit": nssd_debit,
            "nssd_kredit": nssd_kredit,
            "lr_debit": lr_debit,
            "lr_kredit": lr_kredit,
            "neraca_debit": neraca_debit,
            "neraca_kredit": neraca_kredit,
        }

        hasil.append(baris)

        for kolom in total:
            total[kolom] += baris[kolom]

    # Selisih laba atau rugi dipindahkan ke kolom yang lebih kecil.
    selisih_lr = total["lr_kredit"] - total["lr_debit"]

    if selisih_lr > 0:
        total["lr_debit"] += selisih_lr
        total["neraca_kredit"] += selisih_lr
    elif selisih_lr < 0:
        total["lr_kredit"] += abs(selisih_lr)
        total["neraca_debit"] += abs(selisih_lr)

    return {
        "baris": hasil,
        "total": total,
        "seimbang": (
            total["ns_debit"] == total["ns_kredit"]
            and total["adj_debit"] == total["adj_kredit"]
            and total["nssd_debit"] == total["nssd_kredit"]
            and total["lr_debit"] == total["lr_kredit"]
            and total["neraca_debit"] == total["neraca_kredit"]
        ),
    }


def tampilkan_kertas_kerja(data):
    print("=" * 120)
    print("KERTAS KERJA AKUNTANSI 10 KOLOM")
    print("=" * 120)

    judul = (
        f"{'Akun':<30}"
        f"{'NS Debit':>12}{'NS Kredit':>12}"
        f"{'Adj Debit':>12}{'Adj Kredit':>12}"
        f"{'NSSD Debit':>12}{'NSSD Kredit':>12}"
        f"{'LR Debit':>12}{'LR Kredit':>12}"
        f"{'Neraca Debit':>14}{'Neraca Kredit':>14}"
    )
    print(judul)
    print("-" * 120)

    for akun in data["baris"]:
        print(
            f"{akun['nama_akun']:<30}"
            f"{akun['ns_debit']:>12,.2f}"
            f"{akun['ns_kredit']:>12,.2f}"
            f"{akun['adj_debit']:>12,.2f}"
            f"{akun['adj_kredit']:>12,.2f}"
            f"{akun['nssd_debit']:>12,.2f}"
            f"{akun['nssd_kredit']:>12,.2f}"
            f"{akun['lr_debit']:>12,.2f}"
            f"{akun['lr_kredit']:>12,.2f}"
            f"{akun['neraca_debit']:>14,.2f}"
            f"{akun['neraca_kredit']:>14,.2f}"
        )

    print("-" * 120)

    for nama, nilai in data["total"].items():
        print(f"{nama}: Rp{nilai:,.2f}")

    print(
        "STATUS:",
        "SEIMBANG" if data["seimbang"] else "TIDAK SEIMBANG"
    )