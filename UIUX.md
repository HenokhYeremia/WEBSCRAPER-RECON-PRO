# UIUX.md — WebScraper Recon Pro

## Tujuan Desain

UI mengutamakan satu alur kerja yang mudah dipindai:

`Masukkan target → pilih mode → mulai scan → tinjau/filter hasil → ekspor`

Tabel hasil adalah area kerja utama. Konfigurasi dan log dibuat ringkas agar tidak mengambil ruang vertikal secara berlebihan.

## Hirarki Layout

1. **Header** — identitas aplikasi dan status global (`READY`, `SCANNING`, `COMPLETE`, `FAILED`, `NO DATA`).
2. **Target & Mode** — URL, aksi utama, serta empat mode pengambilan data.
3. **Results** — jumlah temuan, filter kategori, hapus hasil, tabel, dan ekspor.
4. **Activity Log** — informasi proses, dapat dilipat dan dibersihkan secara independen.
5. **Status Bar** — pesan singkat tentang aksi terakhir.

## Penempatan Tombol

| Tombol | Lokasi | Alasan |
|---|---|---|
| `START SCAN` | Di kanan input URL | Aksi utama langsung berhubungan dengan target |
| `CLEAR RESULTS` | Header kanan area Results | Aksi destruktif dekat objek yang dipengaruhi |
| `EXPORT CSV/JSON` | Kanan bawah tabel | Aksi lanjutan setelah meninjau hasil |
| `CLEAR LOG` | Header Activity Log | Hanya memengaruhi log |
| `HIDE/SHOW` | Header Activity Log | Mengontrol ruang vertikal panel log |

Tombol hijau menandai ekspor, merah menandai penghapusan hasil, biru menandai aksi scan utama, dan tombol netral digunakan untuk kontrol panel.

## Dimensi dan Responsivitas

- Ukuran awal: **1280×820**.
- Ukuran minimum jendela: **640×520**.
- Lebar kerja minimum workspace: **900 px**.
- Margin workspace: 18 px horizontal.
- Jarak antarkartu: 10 px.
- Tinggi input URL dan tombol scan: minimum 42 px.
- Tinggi area tab mode: 116–148 px.
- Tinggi minimum tabel: 150 px dan memperoleh stretch vertikal utama.
- Tinggi log ketika terbuka: 72 px.

Pada lebar jendela di bawah 900 px, workspace tidak memadatkan kontrol sampai bertumpuk. Scrollbar horizontal muncul otomatis agar pengguna dapat menggeser konten ke kiri dan kanan. Scrollbar vertikal workspace juga tersedia bila tinggi konten melebihi viewport. Console dapat disembunyikan untuk menambah ruang hasil.

Tabel hasil memiliki area scroll horizontal tersendiri. Teks cell tidak dibungkus, lebar kolom berada pada rentang 120–520 px, dan kolom terakhir tidak diregangkan secara paksa. Dengan aturan ini, banyak kolom atau nilai panjang tetap bisa diperiksa tanpa merusak layout halaman.

## State dan Feedback

### Ready

- Input dan tab mode aktif.
- Filter dan aksi hasil nonaktif sampai ada data.
- Badge status hijau.

### Scanning

- Input URL, tab mode, dan tombol scan nonaktif.
- Progress bar indeterminate dan label fase terlihat.
- Badge status kuning.

### Complete

- Kontrol scan aktif kembali.
- Tabel, ekspor, dan hapus hasil aktif.
- Filter aktif hanya untuk hasil Full Auto.
- Badge status hijau.

### Failed / No Data

- Kontrol scan aktif kembali.
- Pesan error tersedia melalui dialog, activity log, dan status bar.
- Badge status merah.

## Aturan Konten

- Label tombol memakai kata kerja yang spesifik terhadap objeknya.
- Pesan status singkat; detail proses masuk ke Activity Log.
- Placeholder memberi contoh format input, bukan instruksi panjang.
- Isi cell panjang dibatasi oleh lebar kolom, tetapi nilai lengkap tersedia melalui tooltip dan dapat ditelusuri dengan scroll horizontal tabel.
- Warna kategori membantu pemindaian visual dan tidak menggantikan teks.

## Checklist Perubahan UI Berikutnya

- Pertahankan tabel sebagai area dengan stretch vertikal terbesar.
- Tempatkan aksi di section objek yang dipengaruhi.
- Jangan menambahkan tombol global untuk aksi lokal.
- Verifikasi layout pada 640×520, 960×680, dan ukuran desktop normal sebelum build.
- Pastikan scrollbar workspace dan scrollbar tabel dapat mencapai sisi paling kanan pada konten panjang.
- Pastikan state disabled/enabled pulih pada jalur sukses dan error.
- Tambahkan tooltip apabila ikon tanpa label digunakan di masa depan.
