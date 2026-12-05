# Optimasi Gambar Artikel — Laporan

Branch: `feature/image-optimization` (di atas `upgrade/laravel-13`)

## Masalah awal

Editor Quill menyimpan gambar sebagai **base64 di dalam kolom `posts.content`**, dan gambar utama
diunggah apa adanya (hingga 5 MB, tanpa resize).

- 14 dari 16 artikel berisi gambar base64: 39 gambar, 28,7 MB, lebar sampai 6000 px
- Kolom `content` 38,3 MB; tabel `posts` 39,6 MB (bagian terbesar database)
- Satu halaman berita bisa berukuran **12,5 MB HTML**; gambar tidak bisa di-cache atau di-lazy-load
- Halaman daftar berita memuat seluruh `content` dan menjalankan query kategori per artikel (N+1)

## Perubahan

| Fase | Isi |
|---|---|
| A | `ImageService` (intervention/image 3, GD): orientasi EXIF, hapus metadata/GPS, maks. 1600 px, WebP q80. Upload gambar dari toolbar Quill ke `admin.editor.upload` (izin `post.create`/`post.edit`). Base64 sisa (paste/drag) diekstrak otomatis saat artikel disimpan. Gambar utama + varian 800/400 px. |
| B | `php artisan posts:optimize-images` (`--dry-run`, `--featured`, `--restore=`) untuk memindahkan gambar lama; backup JSON otomatis di `storage/backups`. |
| C | Query halaman publik tanpa kolom `content`, eager-load kategori (`/berita`: 3 query), `srcset`/`sizes` untuk gambar utama bervarian, `loading="lazy"` untuk gambar di isi artikel, `fetchpriority="high"` untuk gambar utama halaman detail, header `Cache-Control` untuk `/build/assets` (1 tahun) dan `/uploads` (30 hari). |
| D | Pengukuran (di bawah) dan test otomatis (15 test baru). |

## Hasil (salinan database lokal)

| Ukuran | Sebelum | Sesudah |
|---|---|---|
| Kolom `posts.content` | 38,3 MB | 37 KB |
| Tabel `posts` (setelah `OPTIMIZE TABLE`) | 39,6 MB | 0,13 MB |
| Dump database | 41 MB | 2,7 MB (2,4 MB di antaranya data Pulse) |
| Total unduhan semua artikel (HTML + gambar) | 38,3 MB | 7,4 MB (−81%) |
| HTML halaman berita terbesar | 12,5 MB | 27 KB |
| Unduhan total halaman berita terbesar | 12,5 MB | 0,57 MB (−95%) |
| Foto HP 4032×3024 | 2,9 MB | 157 KB (1600 px), 57 KB (800 px), 20 KB (400 px) |
| Query di `/berita` | 2 + 1 per artikel | 3 |

Waktu respons server di Laragon tetap ~0,6–0,7 detik (didominasi overhead lingkungan lokal);
keuntungan utamanya ada di ukuran unduhan. Sebagai gambaran, 12,5 MB di koneksi seluler
2 Mbps butuh ±50 detik, sedangkan HTML 27 KB tampil hampir seketika dan gambar dimuat
bertahap saat pembaca menggulir.

## Menjalankan di server

Lihat bagian "Optimasi gambar artikel" di `docs/upgrade-laravel-13.md`. Ringkasnya: pastikan
`APP_URL` benar, backup, `php artisan posts:optimize-images --dry-run --featured`, lalu jalankan
tanpa `--dry-run`, dan `OPTIMIZE TABLE posts;`.

## Belum termasuk

- Atribut `width`/`height` untuk gambar utama halaman detail dan gambar di isi artikel
  (kartu berita sudah bertinggi tetap lewat CSS).
- Editor deskripsi kategori (`terms/edit`) masih menyimpan gambar sebagai base64.
- File gambar lama (jpg asli gambar utama, gambar yang dihapus dari artikel) tidak dibersihkan
  otomatis.
- Konversi `--featured` baru teruji lewat test otomatis; file gambar utama asli hanya ada di server.

## Prioritas Lighthouse beranda — 5 Desember 2026

Hero beranda sekarang menggunakan `<picture>` dengan crop tengah untuk ponsel portrait
dan varian desktop. Resource tetap eager dengan `fetchpriority="high"`. Ukuran sumber
memperhitungkan pembesaran animasi; file asli tidak ditimpa.

| Varian | Dimensi | Ukuran | Pengurangan dari `bg.avif` 729.720 byte |
| --- | --- | --- | --- |
| Mobile 480 | 480 × 960 | 51.222 byte | 93,0% |
| Mobile 720 | 720 × 1440 | 104.713 byte | 85,7% |
| Desktop 960 | 960 × 720 | 68.333 byte | 90,6% |
| Desktop 1440 | 1440 × 1080 | 147.456 byte | 79,8% |
| Desktop 1920 | 1920 × 1440 | 245.778 byte | 66,3% |

Browser memilih satu varian sesuai media, ukuran layar dan DPR; ukuran seluruh varian
tidak dijumlahkan sebagai transfer halaman. Varian mobile berlaku untuk viewport portrait
di bawah 640 CSS px. Crop dan detail sudah dibandingkan secara visual dengan sumber.
Gambar asli masih digunakan halaman lain yang belum termasuk paket ini.

File hasil sudah disertakan pada `public/images/background/bg-hero-v1-*.avif` sehingga
production tidak memerlukan Python. Untuk membuat ulang pada mesin pengembangan:

```bash
python scripts/optimize-hero.py
```

Script memerlukan Pillow dengan dukungan AVIF. Saat mengubah isi sumber atau pengaturan
kompresi pada rilis berikutnya, ubah versi nama output beserta referensinya di Blade agar
browser/CDN tidak memakai aset versi lama.

### Konversi dua JPEG lama di VPS

Dua file berikut ada pada laporan production tetapi tidak tersedia di salinan lokal:
`featured_image_6ac0806d812a3.jpeg` dan `featured_image_6ae773e402d36.jpeg`.
Konversinya belum dijalankan pada server dari sesi ini. Opsi berulang `--featured-file`
membatasi pemrosesan dan backup ke artikel yang memakai nama file tersebut, sekaligus
mengaktifkan `--featured`. Pencocokan nama bersifat persis, bukan pola wildcard.

Setelah memperbarui kode dan menyertakan semua aset hero, jalankan pemeriksaan:

```bash
docker compose exec app php artisan posts:optimize-images \
  --featured-file=featured_image_6ac0806d812a3.jpeg \
  --featured-file=featured_image_6ae773e402d36.jpeg \
  --dry-run
```

Jalankan konversi dengan nama yang sama tanpa `--dry-run`:

```bash
docker compose exec app php artisan posts:optimize-images \
  --featured-file=featured_image_6ac0806d812a3.jpeg \
  --featured-file=featured_image_6ae773e402d36.jpeg
docker compose exec app php artisan view:clear
```

Command membuat backup baris artikel di `storage/backups/posts-images-*.json`, menyimpan
gambar sebagai WebP dengan varian 400/800 px sesuai alur yang sudah ada, dan memperbarui
referensi gambar artikel. File JPEG asli tetap tersedia. `srcset` otomatis muncul melalui
helper yang sudah dipakai template; `sizes` thumbnail beranda disesuaikan menjadi 112 px
di mobile dan 128 px mulai breakpoint 640 px. Artikel lain tidak ikut diproses.

Untuk pemilihan file eksplisit, status `missing file` atau `failed` menghasilkan exit code
gagal. Jangan menganggap ringkasan jumlah artikel sebagai bukti semua gambar terkonversi;
periksa kolom `Featured`. Pengulangan setelah berhasil menghasilkan `Nothing to optimize.`
Ukuran akhir dua JPEG hanya dapat dilaporkan setelah konversi file aslinya di server.

Pemulihan memakai lokasi backup yang dicetak command:

```bash
docker compose exec app php artisan posts:optimize-images --restore=storage/backups/NAMA_BACKUP.json
```

Sesudah rilis, pastikan request hero memilih `bg-hero-v1-*`, dua thumbnail memakai URL
WebP/variannya, tidak ada 404, lalu ulangi Lighthouse pada profil baseline yang sama.
Paket ini belum mengubah aturan cache Nginx maupun font ikon.
