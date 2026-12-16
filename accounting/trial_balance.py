from decimal import Decimal


def buat_neraca_saldo(buku_besar):
    hasil = []

    total_debit = Decimal("0")
    total_kredit = Decimal("0")

    for kode, akun in buku_besar.items():
        saldo = Decimal(str(akun["saldo_akhir"]))

        saldo_debit = Decimal("0")
        saldo_kredit = Decimal("0")

        if akun["saldo_normal"] == "debit":
            if saldo >= 0:
                saldo_debit = saldo
            else:
                saldo_kredit = abs(saldo)
        else:
            if saldo >= 0:
                saldo_kredit = saldo
            else:
                saldo_debit = abs(saldo)

        total_debit += saldo_debit
        total_kredit += saldo_kredit

        hasil.append({
            "kode_akun": kode,
            "nama_akun": akun["nama_akun"],
            "kategori": akun["kategori"],
            "debit": saldo_debit,
            "kredit": saldo_kredit,
        })

    selisih = total_debit - total_kredit

    return {
        "akun": hasil,
        "total_debit": total_debit,
        "total_kredit": total_kredit,
        "selisih": selisih,
        "seimbang": selisih == 0,
    }


def tampilkan_neraca_saldo(neraca_saldo):
    print("=" * 65)
    print("NERACA SALDO")
    print("=" * 65)

    print(
        f"{'Kode':<10} {'Nama Akun':<30} "
        f"{'Debit':>12} {'Kredit':>12}"
    )

    for akun in neraca_saldo["akun"]:
        print(
            f"{akun['kode_akun']:<10} "
            f"{akun['nama_akun']:<30} "
            f"{akun['debit']:>12,.2f} "
            f"{akun['kredit']:>12,.2f}"
        )

    print("-" * 65)
    print(f"Total Debit : {neraca_saldo['total_debit']:,.2f}")
    print(f"Total Kredit: {neraca_saldo['total_kredit']:,.2f}")
    print(f"Selisih     : {neraca_saldo['selisih']:,.2f}")
    print(
        "Status      : "
        f"{'SEIMBANG' if neraca_saldo['seimbang'] else 'TIDAK SEIMBANG'}"
    )