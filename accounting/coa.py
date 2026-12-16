from copy import deepcopy

JENIS_AKUN = {
    "aset": "debit",
    "liabilitas": "kredit",
    "ekuitas": "kredit",
    "pendapatan": "kredit",
    "beban": "debit",
}

def buat_akun(kode, nama, kategori, saldo_normal=None,
              induk=None, header=False):
    if kategori not in JENIS_AKUN:
        raise ValueError(f"Kategori akun tidak valid: {kategori}")

    return {
        "kode": str(kode),
        "nama": nama,
        "kategori": kategori,
        "saldo_normal": saldo_normal or JENIS_AKUN[kategori],
        "induk": str(induk) if induk else None,
        "header": bool(header),
        "aktif": True,
    }


def buat_template_coa(jenis_usaha="jasa", metode_persediaan="perpetual"):
    jenis_usaha = jenis_usaha.lower()
    metode_persediaan = metode_persediaan.lower()

    if jenis_usaha not in ("jasa", "dagang"):
        raise ValueError("Jenis usaha harus jasa atau dagang.")

    if metode_persediaan not in ("perpetual", "periodik"):
        raise ValueError("Metode harus perpetual atau periodik.")

    akun = [
        # ASET
        buat_akun("1000", "ASET", "aset", header=True),
        buat_akun("1100", "Aset Lancar", "aset", induk="1000", header=True),
        buat_akun("1110", "Kas", "aset", induk="1100"),
        buat_akun("1120", "Bank", "aset", induk="1100"),
        buat_akun("1130", "Piutang Usaha", "aset", induk="1100"),
        buat_akun("1140", "Perlengkapan", "aset", induk="1100"),
        buat_akun("1150", "Sewa Dibayar di Muka", "aset", induk="1100"),

        buat_akun("1200", "Aset Tidak Lancar", "aset", induk="1000", header=True),
        buat_akun("1210", "Peralatan", "aset", induk="1200"),
        buat_akun("1220", "Akumulasi Penyusutan", "aset",
                  saldo_normal="kredit", induk="1200"),

        # LIABILITAS
        buat_akun("2000", "LIABILITAS", "liabilitas", header=True),
        buat_akun("2100", "Liabilitas Jangka Pendek", "liabilitas",
                  induk="2000", header=True),
        buat_akun("2110", "Utang Usaha", "liabilitas", induk="2100"),
        buat_akun("2120", "Utang Gaji", "liabilitas", induk="2100"),
        buat_akun("2130", "Utang Pajak", "liabilitas", induk="2100"),
        buat_akun("2200", "Liabilitas Jangka Panjang", "liabilitas",
                  induk="2000", header=True),
        buat_akun("2210", "Utang Bank", "liabilitas", induk="2200"),

        # EKUITAS
        buat_akun("3000", "EKUITAS", "ekuitas", header=True),
        buat_akun("3100", "Modal Pemilik", "ekuitas", induk="3000"),
        buat_akun("3200", "Prive", "ekuitas", saldo_normal="debit",
                  induk="3000"),
        buat_akun("3300", "Saldo Laba", "ekuitas", induk="3000"),

        # PENDAPATAN
        buat_akun("4000", "PENDAPATAN", "pendapatan", header=True),
        buat_akun("4100", "Pendapatan Usaha", "pendapatan",
                  induk="4000", header=True),

        # BEBAN
        buat_akun("5000", "BEBAN", "beban", header=True),
        buat_akun("6000", "Beban Operasional", "beban",
                  induk="5000", header=True),
        buat_akun("6010", "Beban Gaji", "beban", induk="6000"),
        buat_akun("6020", "Beban Sewa", "beban", induk="6000"),
        buat_akun("6030", "Beban Listrik dan Air", "beban", induk="6000"),
        buat_akun("6040", "Beban Perlengkapan", "beban", induk="6000"),
        buat_akun("6050", "Beban Penyusutan", "beban", induk="6000"),
        buat_akun("6060", "Beban Administrasi", "beban", induk="6000"),

        buat_akun("7000", "Pendapatan dan Beban Lain-lain",
                  "pendapatan", header=True),
        buat_akun("7010", "Pendapatan Bunga", "pendapatan", induk="7000"),
    ]

    if jenis_usaha == "jasa":
        akun.append(
            buat_akun("4110", "Pendapatan Jasa", "pendapatan",
                      induk="4100")
        )

    else:
        akun.extend([
            buat_akun("1160", "Persediaan Barang Dagang", "aset",
                      induk="1100"),
            buat_akun("4110", "Penjualan", "pendapatan",
                      induk="4100"),
            buat_akun("4120", "Retur Penjualan", "pendapatan",
                      saldo_normal="debit", induk="4100"),
            buat_akun("4130", "Potongan Penjualan", "pendapatan",
                      saldo_normal="debit", induk="4100"),
            buat_akun("5100", "Harga Pokok Penjualan", "beban",
                      induk="5000"),
        ])

        if metode_persediaan == "periodik":
            akun.extend([
                buat_akun("5110", "Pembelian", "beban", induk="5000"),
                buat_akun("5120", "Retur Pembelian", "beban",
                          saldo_normal="kredit", induk="5000"),
                buat_akun("5130", "Potongan Pembelian", "beban",
                          saldo_normal="kredit", induk="5000"),
                buat_akun("5140", "Beban Angkut Pembelian", "beban",
                          induk="5000"),
            ])

    akun.append(
        buat_akun("7020", "Beban Bunga", "beban", induk="5000")
    )

    return akun


def validasi_coa(daftar_akun):
    kesalahan = []
    kode_terdaftar = {}

    for akun in daftar_akun:
        kode = akun.get("kode")
        kategori = akun.get("kategori")
        saldo = akun.get("saldo_normal")

        if not kode:
            kesalahan.append("Kode akun tidak boleh kosong.")
            continue

        if kode in kode_terdaftar:
            kesalahan.append(f"Kode akun duplikat: {kode}")
        kode_terdaftar[kode] = akun

        if kategori not in JENIS_AKUN:
            kesalahan.append(f"Kategori tidak valid pada akun {kode}.")

        if saldo not in ("debit", "kredit"):
            kesalahan.append(f"Saldo normal tidak valid pada akun {kode}.")

        if not akun.get("nama"):
            kesalahan.append(f"Nama akun kosong pada kode {kode}.")

    for akun in daftar_akun:
        induk = akun.get("induk")

        if induk:
            akun_induk = kode_terdaftar.get(induk)

            if akun_induk is None:
                kesalahan.append(
                    f"Akun induk {induk} tidak ditemukan untuk {akun['kode']}."
                )
            elif not akun_induk.get("header"):
                kesalahan.append(
                    f"Akun induk {induk} bukan akun header."
                )

    return kesalahan


def tambah_akun(daftar_akun, akun_baru):
    hasil = deepcopy(daftar_akun)
    hasil.append(deepcopy(akun_baru))

    kesalahan = validasi_coa(hasil)
    if kesalahan:
        raise ValueError("; ".join(kesalahan))

    daftar_akun.append(deepcopy(akun_baru))
    return daftar_akun


def ubah_akun(daftar_akun, kode, perubahan):
    hasil = deepcopy(daftar_akun)

    target = next(
        (a for a in hasil if a["kode"] == str(kode)),
        None
    )

    if target is None:
        raise ValueError(f"Akun {kode} tidak ditemukan.")

    if "kode" in perubahan:
        raise ValueError("Kode akun tidak boleh diubah melalui fungsi ini.")

    target.update(perubahan)

    kesalahan = validasi_coa(hasil)
    if kesalahan:
        raise ValueError("; ".join(kesalahan))

    for akun in daftar_akun:
        if akun["kode"] == str(kode):
            akun.update(perubahan)
            return daftar_akun


def nonaktifkan_akun(daftar_akun, kode):
    for akun in daftar_akun:
        if akun["kode"] == str(kode):
            if akun["header"]:
                raise ValueError("Akun header tidak dapat dinonaktifkan.")

            akun["aktif"] = False
            return daftar_akun

    raise ValueError(f"Akun {kode} tidak ditemukan.")


def cari_akun(daftar_akun, kode):
    return next(
        (a for a in daftar_akun if a["kode"] == str(kode)),
        None
    )


def daftar_akun_aktif(daftar_akun):
    return [
        deepcopy(a) for a in daftar_akun
        if a.get("aktif", False) and not a.get("header", False)
    ]