from copy import deepcopy
from datetime import date
from decimal import Decimal, InvalidOperation


def angka_uang(nilai):
    try:
        hasil = Decimal(str(nilai))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"Nilai uang tidak valid: {nilai}")

    if not hasil.is_finite():
        raise ValueError("Nilai uang harus berupa angka yang valid.")

    if hasil < 0:
        raise ValueError("Nilai uang tidak boleh negatif.")

    if hasil != hasil.quantize(Decimal("0.01")):
        raise ValueError("Nilai uang maksimal dua angka desimal.")

    return hasil


def validasi_tanggal(tanggal):
    if isinstance(tanggal, date):
        return tanggal.isoformat()

    try:
        return date.fromisoformat(str(tanggal)).isoformat()
    except (ValueError, TypeError):
        raise ValueError("Tanggal harus menggunakan format YYYY-MM-DD.")


def validasi_jurnal(jurnal, daftar_akun):
    kesalahan = []

    akun_tersedia = {
        a["kode"]: a
        for a in daftar_akun
    }

    baris = jurnal.get("baris", [])

    if len(baris) < 2:
        kesalahan.append("Jurnal minimal memiliki dua baris.")

    total_debit = Decimal("0")
    total_kredit = Decimal("0")

    for nomor, baris_jurnal in enumerate(baris, start=1):
        kode = str(baris_jurnal.get("kode_akun", ""))
        akun = akun_tersedia.get(kode)

        if akun is None:
            kesalahan.append(
                f"Baris {nomor}: akun {kode} tidak ditemukan."
            )
            continue

        if not akun.get("aktif", False):
            kesalahan.append(
                f"Baris {nomor}: akun {kode} tidak aktif."
            )

        if akun.get("header", False):
            kesalahan.append(
                f"Baris {nomor}: akun {kode} adalah akun header."
            )

        try:
            debit = angka_uang(baris_jurnal.get("debit", 0))
            kredit = angka_uang(baris_jurnal.get("kredit", 0))

            if debit > 0 and kredit > 0:
                kesalahan.append(
                    f"Baris {nomor}: debit dan kredit tidak boleh "
                    "diisi bersamaan."
                )

            if debit == 0 and kredit == 0:
                kesalahan.append(
                    f"Baris {nomor}: debit atau kredit harus diisi."
                )

            total_debit += debit
            total_kredit += kredit

        except ValueError as error:
            kesalahan.append(f"Baris {nomor}: {error}")

    if total_debit != total_kredit:
        kesalahan.append(
            f"Jurnal tidak seimbang. Debit: {total_debit}, "
            f"Kredit: {total_kredit}."
        )

    return {
        "valid": len(kesalahan) == 0,
        "kesalahan": kesalahan,
        "total_debit": str(total_debit),
        "total_kredit": str(total_kredit),
    }


def buat_jurnal(tanggal, nomor_bukti, keterangan,
                baris, daftar_akun, sumber="manual"):
    tanggal = validasi_tanggal(tanggal)

    if not nomor_bukti or not str(nomor_bukti).strip():
        raise ValueError("Nomor bukti transaksi wajib diisi.")

    if not keterangan or not str(keterangan).strip():
        raise ValueError("Keterangan transaksi wajib diisi.")

    jurnal = {
        "tanggal": tanggal,
        "nomor_bukti": str(nomor_bukti).strip(),
        "keterangan": str(keterangan).strip(),
        "sumber": str(sumber),
        "baris": deepcopy(baris),
        "status": "draft",
    }

    hasil = validasi_jurnal(jurnal, daftar_akun)

    if not hasil["valid"]:
        raise ValueError("; ".join(hasil["kesalahan"]))

    jurnal["total_debit"] = hasil["total_debit"]
    jurnal["total_kredit"] = hasil["total_kredit"]

    return jurnal


def posting_jurnal(jurnal, daftar_akun):
    if jurnal.get("status") != "draft":
        raise ValueError("Hanya jurnal berstatus draft yang dapat diposting.")

    hasil = validasi_jurnal(jurnal, daftar_akun)

    if not hasil["valid"]:
        raise ValueError("; ".join(hasil["kesalahan"]))

    jurnal_posting = deepcopy(jurnal)
    jurnal_posting["status"] = "posted"

    return jurnal_posting


def batalkan_posting(jurnal):
    if jurnal.get("status") != "posted":
        raise ValueError("Hanya jurnal posted yang dapat dibatalkan.")

    jurnal_batal = deepcopy(jurnal)
    jurnal_batal["status"] = "reversed"

    return jurnal_batal