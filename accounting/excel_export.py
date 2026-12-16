from io import BytesIO
from decimal import Decimal

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins


# =========================================================
# KONFIGURASI
# =========================================================

WARNA_HEADER = "1F4E78"
WARNA_SUBHEADER = "D9EAF7"
WARNA_TOTAL = "DDEBF7"
WARNA_LABA = "E2F0D9"
WARNA_PUTIH = "FFFFFF"

FORMAT_RUPIAH = '"Rp" #,##0;[Red]-"Rp" #,##0;"Rp" 0'
FORMAT_TANGGAL = "DD-MM-YYYY"

GARIS_TIPIS = Side(style="thin", color="B7C9D6")
GARIS_TEBAL = Side(style="medium", color="1F4E78")

BORDER_NORMAL = Border(
    left=GARIS_TIPIS,
    right=GARIS_TIPIS,
    top=GARIS_TIPIS,
    bottom=GARIS_TIPIS,
)


# =========================================================
# FUNGSI BANTU
# =========================================================

def nilai_excel(nilai):
    if isinstance(nilai, Decimal):
        return float(nilai)
    return nilai


def buat_judul(ws, judul, jumlah_kolom, subjudul=None):
    ws.merge_cells(
        start_row=1,
        start_column=1,
        end_row=1,
        end_column=jumlah_kolom,
    )

    sel = ws.cell(row=1, column=1, value=judul)
    sel.font = Font(
        name="Arial",
        size=15,
        bold=True,
        color=WARNA_PUTIH,
    )
    sel.fill = PatternFill("solid", fgColor=WARNA_HEADER)
    sel.alignment = Alignment(horizontal="center", vertical="center")

    ws.row_dimensions[1].height = 30

    if subjudul:
        ws.merge_cells(
            start_row=2,
            start_column=1,
            end_row=2,
            end_column=jumlah_kolom,
        )

        sel = ws.cell(row=2, column=1, value=subjudul)
        sel.font = Font(
            name="Arial",
            size=10,
            italic=True,
            color="666666",
        )
        sel.alignment = Alignment(horizontal="center")


def buat_header(ws, kolom, baris=4):
    for nomor, nama in enumerate(kolom, start=1):
        sel = ws.cell(row=baris, column=nomor, value=nama)
        sel.font = Font(
            name="Arial",
            bold=True,
            color=WARNA_PUTIH,
        )
        sel.fill = PatternFill("solid", fgColor=WARNA_HEADER)
        sel.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )
        sel.border = BORDER_NORMAL

    ws.row_dimensions[baris].height = 30


def format_sheet(ws, jumlah_kolom, baris_header=4):
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = f"A{baris_header + 1}"

    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    ws.page_margins = PageMargins(
        left=0.25,
        right=0.25,
        top=0.5,
        bottom=0.5,
        header=0.2,
        footer=0.2,
    )

    ws.print_title_rows = f"1:{baris_header}"

    # Jangan menimpa font yang sudah dibuat oleh fungsi lain.
    for baris in ws.iter_rows():
        for sel in baris:
            sel.alignment = Alignment(
                vertical="center",
                horizontal=sel.alignment.horizontal,
                wrap_text=sel.alignment.wrap_text,
            )

            if sel.row > baris_header and sel.value is not None:
                sel.border = BORDER_NORMAL

    # Lebar kolom otomatis.
    for nomor in range(1, jumlah_kolom + 1):
        huruf = get_column_letter(nomor)
        panjang = 0

        for sel in ws[huruf]:
            if sel.value is not None:
                panjang = max(panjang, len(str(sel.value)))

        ws.column_dimensions[huruf].width = min(
            max(panjang + 3, 12),
            35,
        )

    ws.sheet_format.defaultRowHeight = 20


def format_angka(ws, kolom, mulai=5, akhir=None):
    akhir = akhir or ws.max_row

    for baris in range(mulai, akhir + 1):
        for huruf in kolom:
            ws[f"{huruf}{baris}"].number_format = FORMAT_RUPIAH


def format_total(ws, baris, jumlah_kolom):
    for nomor in range(1, jumlah_kolom + 1):
        sel = ws.cell(row=baris, column=nomor)
        sel.font = Font(
            name="Arial",
            bold=True,
            color="000000",
        )
        sel.fill = PatternFill("solid", fgColor=WARNA_TOTAL)
        sel.border = Border(
            top=GARIS_TEBAL,
            bottom=GARIS_TIPIS,
        )


def tulis_total(ws, baris, kolom, nilai):
    ws.cell(
        row=baris,
        column=kolom,
        value=nilai_excel(nilai),
    )


# =========================================================
# 1. DAFTAR AKUN
# =========================================================

def sheet_coa(wb, daftar_akun):
    ws = wb.create_sheet("COA")

    kolom = [
        "Kode Akun",
        "Nama Akun",
        "Kategori",
        "Saldo Normal",
        "Aktif",
        "Header",
    ]

    buat_judul(ws, "DAFTAR AKUN (CHART OF ACCOUNTS)", len(kolom))
    buat_header(ws, kolom)

    for akun in daftar_akun:
        ws.append([
            akun.get("kode", ""),
            akun.get("nama", ""),
            akun.get("kategori", ""),
            akun.get("saldo_normal", ""),
            "Ya" if akun.get("aktif", False) else "Tidak",
            "Ya" if akun.get("header", False) else "Tidak",
        ])

    format_sheet(ws, len(kolom))
    return ws


# =========================================================
# 2. JURNAL UMUM
# =========================================================

def sheet_jurnal(wb, daftar_jurnal, daftar_akun):
    ws = wb.create_sheet("Jurnal Umum")

    kolom = [
        "Tanggal",
        "Nomor Bukti",
        "Keterangan",
        "Kode Akun",
        "Nama Akun",
        "Debit",
        "Kredit",
        "Status",
    ]

    buat_judul(ws, "JURNAL UMUM", len(kolom))
    buat_header(ws, kolom)

    nama_akun = {
        str(akun["kode"]): akun["nama"]
        for akun in daftar_akun
    }

    for jurnal in daftar_jurnal:
        for baris in jurnal.get("baris", []):
            kode = str(baris.get("kode_akun", ""))

            ws.append([
                jurnal.get("tanggal", ""),
                jurnal.get("nomor_bukti", ""),
                jurnal.get("keterangan", ""),
                kode,
                nama_akun.get(kode, "Akun tidak ditemukan"),
                nilai_excel(Decimal(str(baris.get("debit", 0)))),
                nilai_excel(Decimal(str(baris.get("kredit", 0)))),
                jurnal.get("status", ""),
            ])

    baris_akhir = ws.max_row

    if baris_akhir >= 5:
        baris_total = baris_akhir + 1

        ws.cell(baris_total, 5, "TOTAL")
        ws.cell(baris_total, 6, f"=SUM(F5:F{baris_akhir})")
        ws.cell(baris_total, 7, f"=SUM(G5:G{baris_akhir})")

        format_total(ws, baris_total, len(kolom))
        format_angka(ws, ["F", "G"], 5, baris_total)

    for baris in range(5, baris_akhir + 1):
        ws.cell(baris, 1).number_format = FORMAT_TANGGAL

    format_sheet(ws, len(kolom))
    return ws


# =========================================================
# 3. BUKU BESAR
# =========================================================

def sheet_buku_besar(wb, buku_besar):
    ws = wb.create_sheet("Buku Besar")

    kolom = [
        "Kode Akun",
        "Nama Akun",
        "Tanggal",
        "Nomor Bukti",
        "Keterangan",
        "Debit",
        "Kredit",
        "Saldo",
    ]

    buat_judul(ws, "BUKU BESAR", len(kolom))
    buat_header(ws, kolom)

    for kode, akun in buku_besar.items():
        transaksi = akun.get("transaksi", [])

        if not transaksi:
            ws.append([
                kode,
                akun.get("nama_akun", ""),
                "",
                "",
                "Belum ada transaksi",
                0,
                0,
                nilai_excel(akun.get("saldo_akhir", 0)),
            ])
            continue

        for item in transaksi:
            ws.append([
                kode,
                akun.get("nama_akun", ""),
                item.get("tanggal", ""),
                item.get("nomor_bukti", ""),
                item.get("keterangan", ""),
                nilai_excel(item.get("debit", 0)),
                nilai_excel(item.get("kredit", 0)),
                nilai_excel(item.get("saldo", 0)),
            ])

        ws.append([
            kode,
            akun.get("nama_akun", ""),
            "",
            "",
            "TOTAL AKUN",
            nilai_excel(akun.get("total_debit", 0)),
            nilai_excel(akun.get("total_kredit", 0)),
            nilai_excel(akun.get("saldo_akhir", 0)),
        ])

        format_total(ws, ws.max_row, len(kolom))

    for baris in range(5, ws.max_row + 1):
        ws.cell(baris, 3).number_format = FORMAT_TANGGAL

    format_angka(ws, ["F", "G", "H"])
    format_sheet(ws, len(kolom))
    return ws


# =========================================================
# 4. NERACA SALDO
# =========================================================

def sheet_neraca_saldo(wb, neraca_saldo):
    ws = wb.create_sheet("Neraca Saldo")

    kolom = [
        "Kode Akun",
        "Nama Akun",
        "Kategori",
        "Debit",
        "Kredit",
    ]

    buat_judul(ws, "NERACA SALDO", len(kolom))
    buat_header(ws, kolom)

    for akun in neraca_saldo["akun"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            akun["kategori"],
            nilai_excel(akun["debit"]),
            nilai_excel(akun["kredit"]),
        ])

    baris_akhir = ws.max_row
    baris_total = baris_akhir + 1

    ws.cell(baris_total, 3, "TOTAL")
    ws.cell(baris_total, 4, f"=SUM(D5:D{baris_akhir})")
    ws.cell(baris_total, 5, f"=SUM(E5:E{baris_akhir})")

    format_total(ws, baris_total, len(kolom))
    format_angka(ws, ["D", "E"], 5, baris_total)

    baris_status = baris_total + 2
    ws.cell(baris_status, 1, "Status")
    ws.cell(
        baris_status,
        2,
        "SEIMBANG" if neraca_saldo["seimbang"] else "TIDAK SEIMBANG",
    )

    format_sheet(ws, len(kolom))
    return ws


# =========================================================
# 5. KERTAS KERJA 10 KOLOM
# =========================================================

def sheet_kertas_kerja(wb, kertas_kerja):
    ws = wb.create_sheet("Kertas Kerja")

    kolom = [
        "Kode Akun",
        "Nama Akun",
        "NS Debit",
        "NS Kredit",
        "Adj Debit",
        "Adj Kredit",
        "NSSD Debit",
        "NSSD Kredit",
        "LR Debit",
        "LR Kredit",
        "Neraca Debit",
        "Neraca Kredit",
    ]

    buat_judul(
        ws,
        "KERTAS KERJA AKUNTANSI 10 KOLOM",
        len(kolom),
    )
    buat_header(ws, kolom)

    for akun in kertas_kerja["baris"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            nilai_excel(akun["ns_debit"]),
            nilai_excel(akun["ns_kredit"]),
            nilai_excel(akun["adj_debit"]),
            nilai_excel(akun["adj_kredit"]),
            nilai_excel(akun["nssd_debit"]),
            nilai_excel(akun["nssd_kredit"]),
            nilai_excel(akun["lr_debit"]),
            nilai_excel(akun["lr_kredit"]),
            nilai_excel(akun["neraca_debit"]),
            nilai_excel(akun["neraca_kredit"]),
        ])

    baris_akhir = ws.max_row
    baris_total = baris_akhir + 1

    total = kertas_kerja["total"]

    ws.cell(baris_total, 2, "TOTAL")

    kolom_rumus = {
        3: "ns_debit",
        4: "ns_kredit",
        5: "adj_debit",
        6: "adj_kredit",
        7: "nssd_debit",
        8: "nssd_kredit",
    }

    for nomor in kolom_rumus:
        huruf = get_column_letter(nomor)
        ws.cell(
            baris_total,
            nomor,
            f"=SUM({huruf}5:{huruf}{baris_akhir})",
        )

    ws.cell(baris_total, 9, nilai_excel(total["lr_debit"]))
    ws.cell(baris_total, 10, nilai_excel(total["lr_kredit"]))
    ws.cell(baris_total, 11, nilai_excel(total["neraca_debit"]))
    ws.cell(baris_total, 12, nilai_excel(total["neraca_kredit"]))

    format_total(ws, baris_total, len(kolom))

    format_angka(
        ws,
        ["C", "D", "E", "F", "G", "H", "I", "J", "K", "L"],
        5,
        baris_total,
    )

    baris_status = baris_total + 2
    ws.cell(baris_status, 1, "Status")
    ws.cell(
        baris_status,
        2,
        "SEIMBANG" if kertas_kerja["seimbang"] else "TIDAK SEIMBANG",
    )

    format_sheet(ws, len(kolom))
    return ws


# =========================================================
# 6. LAPORAN LABA RUGI
# =========================================================

def sheet_laba_rugi(wb, laba_rugi):
    ws = wb.create_sheet("Laba Rugi")

    kolom = [
        "Kode Akun",
        "Nama Akun",
        "Jumlah",
    ]

    buat_judul(ws, "LAPORAN LABA RUGI", len(kolom))
    buat_header(ws, kolom, 4)

    baris = 5

    # PENDAPATAN
    ws.cell(baris, 1, "PENDAPATAN")
    format_total(ws, baris, len(kolom))
    baris += 1

    awal_pendapatan = baris

    for akun in laba_rugi["pendapatan"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            nilai_excel(akun["jumlah"]),
        ])
        baris += 1

    akhir_pendapatan = baris - 1

    ws.cell(baris, 2, "TOTAL PENDAPATAN")
    ws.cell(
        baris,
        3,
        f"=SUM(C{awal_pendapatan}:C{akhir_pendapatan})"
        if akhir_pendapatan >= awal_pendapatan else "=0",
    )
    format_total(ws, baris, len(kolom))

    baris_total_pendapatan = baris
    baris += 1

    # BEBAN
    ws.cell(baris, 1, "BEBAN")
    format_total(ws, baris, len(kolom))
    baris += 1

    awal_beban = baris

    for akun in laba_rugi["beban"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            nilai_excel(akun["jumlah"]),
        ])
        baris += 1

    akhir_beban = baris - 1

    ws.cell(baris, 2, "TOTAL BEBAN")
    ws.cell(
        baris,
        3,
        f"=SUM(C{awal_beban}:C{akhir_beban})"
        if akhir_beban >= awal_beban else "=0",
    )
    format_total(ws, baris, len(kolom))

    baris_total_beban = baris
    baris += 1

    # LABA / RUGI BERSIH
    ws.cell(baris, 2, "LABA / RUGI BERSIH")
    ws.cell(
        baris,
        3,
        f"=C{baris_total_pendapatan}-C{baris_total_beban}",
    )
    format_total(ws, baris, len(kolom))

    for sel in ws[baris]:
        sel.fill = PatternFill("solid", fgColor=WARNA_LABA)

    format_angka(ws, ["C"], 5, ws.max_row)
    format_sheet(ws, len(kolom))

    return ws


# =========================================================
# 7. NERACA
# =========================================================

def sheet_neraca(wb, neraca):
    ws = wb.create_sheet("Neraca")

    kolom = [
        "Kode Akun",
        "Nama Akun",
        "Jumlah",
    ]

    buat_judul(
        ws,
        "LAPORAN POSISI KEUANGAN (NERACA)",
        len(kolom),
    )
    buat_header(ws, kolom)

    baris = 5

    # ASET
    ws.cell(baris, 1, "ASET")
    format_total(ws, baris, len(kolom))
    baris += 1

    awal_aset = baris

    for akun in neraca["aset"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            nilai_excel(akun["jumlah"]),
        ])
        baris += 1

    akhir_aset = baris - 1

    ws.cell(baris, 2, "TOTAL ASET")
    ws.cell(
        baris,
        3,
        f"=SUM(C{awal_aset}:C{akhir_aset})"
        if akhir_aset >= awal_aset else "=0",
    )
    format_total(ws, baris, len(kolom))

    baris_total_aset = baris
    baris += 1

    # LIABILITAS
    ws.cell(baris, 1, "LIABILITAS")
    format_total(ws, baris, len(kolom))
    baris += 1

    awal_liabilitas = baris

    for akun in neraca["liabilitas"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            nilai_excel(akun["jumlah"]),
        ])
        baris += 1

    akhir_liabilitas = baris - 1

    ws.cell(baris, 2, "TOTAL LIABILITAS")
    ws.cell(
        baris,
        3,
        f"=SUM(C{awal_liabilitas}:C{akhir_liabilitas})"
        if akhir_liabilitas >= awal_liabilitas else "=0",
    )
    format_total(ws, baris, len(kolom))

    baris_total_liabilitas = baris
    baris += 1

    # EKUITAS
    ws.cell(baris, 1, "EKUITAS")
    format_total(ws, baris, len(kolom))
    baris += 1

    awal_ekuitas = baris

    for akun in neraca["ekuitas"]:
        ws.append([
            akun["kode_akun"],
            akun["nama_akun"],
            nilai_excel(akun["jumlah"]),
        ])
        baris += 1

    ws.append([
        "",
        "Laba/Rugi Periode Berjalan",
        nilai_excel(neraca["laba_bersih"]),
    ])
    baris += 1

    akhir_ekuitas = baris - 1

    ws.cell(baris, 2, "TOTAL EKUITAS")
    ws.cell(
        baris,
        3,
        f"=SUM(C{awal_ekuitas}:C{akhir_ekuitas})",
    )
    format_total(ws, baris, len(kolom))

    baris_total_ekuitas = baris
    baris += 1

    # TOTAL LIABILITAS + EKUITAS
    ws.cell(baris, 2, "TOTAL LIABILITAS + EKUITAS")
    ws.cell(
        baris,
        3,
        f"=C{baris_total_liabilitas}+C{baris_total_ekuitas}",
    )
    format_total(ws, baris, len(kolom))

    baris_total_liabilitas_ekuitas = baris
    baris += 1

    # SELISIH
    ws.cell(baris, 2, "SELISIH")
    ws.cell(
        baris,
        3,
        f"=C{baris_total_aset}-C{baris_total_liabilitas_ekuitas}",
    )
    format_total(ws, baris, len(kolom))

    format_angka(ws, ["C"], 5, ws.max_row)

    baris_status = ws.max_row + 2
    ws.cell(baris_status, 1, "Status")
    ws.cell(
        baris_status,
        2,
        "SEIMBANG" if neraca["seimbang"] else "TIDAK SEIMBANG",
    )

    format_sheet(ws, len(kolom))
    return ws


# =========================================================
# FUNGSI UTAMA EKSPOR EXCEL
# =========================================================

def export_laporan_excel(
    daftar_akun,
    daftar_jurnal,
    buku_besar,
    neraca_saldo,
    kertas_kerja,
    laba_rugi,
    neraca,
):
    wb = Workbook()

    ws_default = wb.active
    wb.remove(ws_default)

    sheet_coa(wb, daftar_akun)

    sheet_jurnal(
        wb,
        daftar_jurnal,
        daftar_akun,
    )

    sheet_buku_besar(
        wb,
        buku_besar,
    )

    sheet_neraca_saldo(
        wb,
        neraca_saldo,
    )

    sheet_kertas_kerja(
        wb,
        kertas_kerja,
    )

    sheet_laba_rugi(
        wb,
        laba_rugi,
    )

    sheet_neraca(
        wb,
        neraca,
    )

    try:
        wb.calculation.fullCalcOnLoad = True
        wb.calculation.forceFullCalc = True
        wb.calculation.calcMode = "auto"
    except AttributeError:
        pass

    hasil = BytesIO()
    wb.save(hasil)
    hasil.seek(0)

    return hasil