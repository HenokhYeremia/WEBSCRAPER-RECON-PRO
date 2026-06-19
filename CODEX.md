# CODEX.md — Catatan Implementasi

## Ruang Lingkup

Dokumen ini mencatat perubahan antarmuka **WebScraper Recon Pro** pada `SCRAPING-DATA/main.py` dan cara menghasilkan `SCRAPING-DATA/dist/WebScraperPro.exe`. Acuan arsitektur project tetap berada di `OPENCODE.md`.

## Hasil Implementasi

- Workspace dibagi menjadi empat area yang urut: header status, target dan mode, hasil, serta activity log.
- Ukuran awal tetap 1280×820, sedangkan batas minimum jendela menjadi 640×520.
- Workspace memakai `QScrollArea` dengan lebar kerja minimum 900 px. Pada jendela sempit, konten dapat digeser ke kiri/kanan dan atas/bawah tanpa menumpuk atau memotong kontrol.
- Area konfigurasi dipadatkan agar tabel hasil selalu mendapat ruang utama.
- Tombol `CLEAR RESULTS` dipindahkan ke header hasil. Tombol ini tidak lagi terlihat seolah-olah membersihkan console.
- Console mempunyai aksi terpisah `CLEAR LOG` dan `HIDE/SHOW`.
- Filter kategori ditempatkan di header hasil dan hanya aktif untuk hasil Full Auto.
- Tombol ekspor dikelompokkan di kanan bawah tabel hasil.
- URL dapat dijalankan dengan tombol `START SCAN` atau tombol Enter.
- URL, pilihan mode, dan tombol scan dikunci selama worker berjalan untuk mencegah perubahan state.
- Mode scan disimpan saat proses dimulai sehingga hasil tidak salah diperlakukan apabila tab berubah.
- Progress/fase sekarang benar-benar ditampilkan selama worker berjalan.
- Exception yang lolos dari worker dikirim kembali ke UI dan ditampilkan sebagai status gagal.
- Kolom tabel dibentuk dari gabungan key seluruh row sehingga field yang hanya muncul pada row berikutnya tidak hilang.
- Tabel hasil memakai horizontal scroll per-pixel, tidak membungkus teks, dan tidak memaksa kolom terakhir memenuhi viewport.
- Lebar kolom hasil dijaga pada rentang 120–520 px; nilai lengkap tetap tersedia melalui tooltip dan kolom yang melewati viewport dapat dicapai dengan scrollbar horizontal.
- Memperbaiki `NameError: name 't' is not defined` pada fase `Hidden Data Mining`; iterasi atribut `data-*` sekarang menggunakan elemen BeautifulSoup yang berada dalam scope.

## Struktur yang Relevan

| File | Fungsi |
|---|---|
| `SCRAPING-DATA/main.py` | Layout, theme, state UI, worker thread, tabel hasil, dan ekspor |
| `SCRAPING-DATA/scraper.py` | Facade engine scraping dan reconnaissance |
| `SCRAPING-DATA/build.spec` | Konfigurasi build yang dipakai `build_exe.bat` |
| `SCRAPING-DATA/dist/WebScraperPro.exe` | Artefak Windows hasil build |
| `UIUX.md` | Aturan layout dan perilaku komponen UI |

## Menjalankan dari Source

```powershell
cd D:\Python-Project\SCRAPING-DATA
python -m pip install -r requirements.txt
python main.py
```

## Build EXE

Cara normal:

```powershell
cd D:\Python-Project\SCRAPING-DATA
.\build_exe.bat
```

Cara non-interaktif:

```powershell
python -m PyInstaller build.spec --clean --noconfirm
```

Output harus berada di `SCRAPING-DATA/dist/WebScraperPro.exe`.

## Hasil Verifikasi 19 Juni 2026

- Kompilasi Python untuk `main.py`, `scraper.py`, `scraper_core.py`, `scraper_recon.py`, dan `scraper_network.py`: **lulus**.
- Uji UI offscreen pada jendela 700×600: scrollbar workspace aktif dengan rentang horizontal 210–214 px.
- Uji tabel dengan empat kolom dan nilai panjang: scrollbar horizontal aktif dengan rentang 553 px; lebar kolom terukur 215, 120, 520, dan 520 px.
- Pratinjau ukuran sempit tersimpan di `SCRAPING-DATA/ui-preview-responsive.png`.
- Build PyInstaller berhasil dan menghasilkan ulang `SCRAPING-DATA/dist/WebScraperPro.exe` dengan perubahan UI terbaru.
- Regression test fase `Hidden Data Mining` dengan dua atribut `data-*`: **lulus**; EXE dibangun ulang setelah perbaikan.

## Verifikasi Minimum

```powershell
python -m py_compile main.py scraper.py scraper_core.py scraper_recon.py scraper_network.py
python -m PyInstaller build.spec --clean --noconfirm
```

Checklist manual setelah build:

1. Buka EXE pada ukuran 640×520, 960×680, dan ukuran desktop normal.
2. Pada ukuran di bawah lebar kerja 900 px, pastikan scrollbar workspace dapat membawa pengguna ke kontrol paling kiri dan kanan tanpa tumpang tindih.
3. Isi tabel dengan beberapa kolom dan nilai panjang, lalu pastikan scrollbar horizontal tabel dapat mencapai kolom terakhir.
4. Jalankan setiap mode dengan input valid dan invalid.
5. Pastikan kontrol terkunci ketika scan berlangsung dan aktif kembali sesudah selesai/gagal.
6. Uji filter Full Auto, `CLEAR RESULTS`, `CLEAR LOG`, `HIDE/SHOW`, serta ekspor CSV/JSON.

## Batasan

- Perubahan ini tidak mengubah algoritma reconnaissance atau request jaringan.
- Tema masih menggunakan Qt Style Sheet dan font Segoe UI dengan fallback bawaan Qt.
- Pengujian target nyata bergantung pada jaringan, izin target, timeout, dan respons server.
