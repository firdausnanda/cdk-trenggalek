# Rencana Peningkatan Performa Aplikasi CDK Trenggalek

Tanggal: 5 Desember 2026  
Status: tampilan awal hero dan aset hero responsif sudah diimplementasikan secara lokal. Konversi dua JPEG di VPS siap dijalankan dengan pemilihan file terarah. Konfigurasi server belum diubah dan hasil Lighthouse sesudah perubahan belum diukur.  
Dasar: laporan HTML Lighthouse lengkap pengguna dan pemeriksaan repository lokal. Revisi ini menggantikan asumsi dari screenshot awal.

## Hasil implementasi paket awal

- `resources/views/public/pages/beranda.blade.php`: judul, paragraf deskripsi (elemen LCP baseline), CTA, dan kelompok statistik tidak lagi menggunakan `data-reveal` atau delay tampil.
- Statistik hero memakai nilai akhir yang sudah dirender oleh PHP beserta format bahasa/rupiah. Direktif `x-count` pada hero dilepas agar angka tidak direset ke nol lalu dianimasikan saat inisialisasi Alpine.
- Reveal bagian bawah halaman, penghitung pada komponen lain, animasi gambar hero, dan tata letak tetap mengikuti implementasi sebelumnya. Progres paket gambar dicatat di bawah; cache dan font belum termasuk perubahan saat ini.
- Validasi berhasil: `npm run build`, kompilasi template melalui BladeCompiler, pemeriksaan sintaks PHP hasil kompilasi, dan `git diff --check`.
- Pada paket awal, pengujian `PublicLocaleTest`, `SeoMetadataTest`, dan `SmartHutServiceTest` terhenti ketika PHPUnit membaca bootstrap. Pada paket gambar, pengujian dapat dijalankan dengan pemuatan Composer langsung dan SQLite terisolasi; hasilnya dicatat di bawah. Tidak ada klaim bahwa pengujian SEO/SMART-HUT yang sebelumnya terhenti telah lulus.
- Server HTTP lokal tidak aktif pada pemeriksaan; tampilan browser dan Lighthouse ulang belum diverifikasi. Setelah update kode di VPS, jalankan `docker compose exec app php artisan view:clear`, lalu ulangi audit mobile dengan kondisi baseline yang sama.

## Hasil implementasi prioritas gambar

- [x] Buat lima aset hero AVIF dengan nama versi baru; sumber asli tetap tersedia.
- [x] Terapkan `<picture>` dan `srcset` pada hero beranda, dengan crop tengah portrait untuk ponsel di bawah 640 px. Prioritas gambar tetap high tanpa lazy loading.
- [x] Bandingkan crop dan detail hasil kompresi dengan sumber asli secara visual.
- [x] Sesuaikan `sizes` thumbnail kecil dengan ukuran tampil 112/128 CSS px.
- [x] Tambahkan `--featured-file` berulang pada `posts:optimize-images` untuk membatasi konversi dan backup ke nama gambar yang dipilih. Berkas asli tetap disimpan dan `--restore` tetap tersedia.
- [x] Verifikasi build production, sintaks PHP, kompilasi Blade, dimensi/decode lima gambar, dan whitespace diff.
- [x] Pengujian gambar: 7 test `ImageServiceTest` lulus; 5 test command lulus, termasuk pemilihan dua file tanpa mengubah artikel ketiga, dry-run, backup/restore, pengulangan, dan file hilang. Test command terakhir mencatat 35 assertion.
- [ ] Jalankan konversi dua JPEG asli di VPS. File yang tercatat pada Lighthouse tidak tersedia di salinan lokal dan domain tidak dapat diresolusikan dari sesi ini; ukuran hasil dua file tersebut belum dapat dilaporkan.
- [ ] Uji tampilan browser serta Lighthouse ulang setelah rilis pada situs yang diuji.

Hasil aset hero dibanding sumber 729.720 byte: mobile 51.222 / 104.713 byte (turun sekitar 93% / 86%); desktop 68.333 / 147.456 / 245.778 byte (turun sekitar 91% / 80% / 66%). Browser memilih satu varian, bukan seluruh file.

Pengujian tambahan `PublicLocaleTest` menjalankan 13 test: 12 lulus, 1 gagal pada validasi form kontak karena fixture mengirim POST kosong tanpa token waktu `_ts`, sehingga terkena antispam sebelum validasi nama. Kegagalan yang sama terulang saat test tersebut dijalankan sendiri; kode form kontak tidak diubah pada paket ini. Tidak ada klaim semua test lulus.

Perintah lengkap dry-run, konversi dua JPEG di Docker, dan pemulihan tersedia di `docs/image-optimization.md`, bagian “Prioritas Lighthouse beranda”. Aset hasil sudah disertakan; Python/Pillow hanya diperlukan untuk regenerasi pada mesin pengembangan.

## 1. Sasaran dan batas pengukuran

Skor awal pada lampiran: Performance **60**, Accessibility **100**, Best Practices **100**, SEO **100**.

Sasaran implementasi: Performance minimal **90** pada profil Lighthouse yang sama dengan pengujian awal, dengan tiga kategori lain tetap 100. Sasaran ini perlu dibuktikan melalui pengujian; estimasi penghematan audit tidak menjamin kenaikan skor tertentu.

Laporan menguji `https://cdktrenggalek.dishut.jatimprov.go.id/` pada **5 Desember 2026, 19.24.51 WIB**, menggunakan **Lighthouse 13.5.0**, form factor **mobile**, dan throttling **simulate** dengan perlambatan CPU 4x. Konfigurasi jaringan model: RTT 150 ms dan throughput 1.638,4 Kbps. `screenEmulation.disabled=true`; pengulangan harus mempertahankan viewport Device Mode yang dipakai, bukan hanya memilih Mobile. Bounding rectangle laporan menunjukkan viewport lebar sekitar 412 px. Hasil ini berlaku untuk beranda pada satu pengujian, bukan dashboard admin atau seluruh halaman.

| Metrik | Baseline | Target penerimaan awal |
| --- | --- | --- |
| Performance | 60 dari lampiran | Median minimal 90, profil pengujian yang sama |
| FCP | 3,33 detik | Maksimal 1,8 detik |
| LCP | 6,94 detik | Maksimal 2,5 detik |
| Speed Index | 12,94 detik | Maksimal sekitar 3,4 detik |
| TBT | 100 ms, sudah baik | Pertahankan maksimal 200 ms pada Lighthouse |
| CLS | 0, sudah baik | Pertahankan; batas maksimal 0,1 |
| Accessibility / Best Practices / SEO | 100 / 100 / 100 | Tetap 100 / 100 / 100 |

Target waktu merupakan sasaran awal yang harus dievaluasi terhadap perangkat dan jaringan pengujian. Untuk pengalaman pengguna nyata, pantau LCP/CLS dan INP; TBT adalah metrik laboratorium, bukan pengganti pengukuran INP lapangan. Jika data lapangan tersedia, sasaran INP maksimal 200 ms pada persentil ke-75.

## 2. Temuan dan prioritas

| Prioritas | Temuan Lighthouse | Bukti proyek / status verifikasi | Arah perbaikan |
| --- | --- | --- | --- |
| P1 | LCP 6,94 detik / Speed Index 12,94 detik | Elemen LCP adalah paragraf deskripsi hero `p.mt-6[data-reveal]`; CSS menyembunyikannya sampai observer JS memicu reveal | Tampilkan judul, paragraf, CTA dan statistik awal tanpa menunggu reveal; uji dampaknya terlebih dahulu |
| P1 | Improve image delivery: estimasi 1.111 KiB | Hero 729.720 byte dan dua thumbnail JPEG lama 287.817 / 203.585 byte termasuk resource yang benar-benar dimuat | Optimalkan hero dan konversi gambar lama melalui alur yang sudah tersedia |
| P1 | Render-blocking requests: estimasi 1.630 ms | CSS publik: transfer 29.702 byte, ukuran terurai 172.204 byte; `email-decode.min.js` Cloudflare juga tercantum | Kurangi CSS/font ikon; evaluasi injeksi script Cloudflare secara terpisah |
| P2 | Efficient cache lifetimes: estimasi 718 KiB | Laporan mengonfirmasi TTL 0 pada `bg.avif` dan `language-id.svg` saat audit; aturan `/images/` belum ada di Nginx lokal | Tambahkan cache `/images/` dengan strategi perubahan URL |
| P2 | Font display: estimasi 70 ms | File yang ditandai tepatnya Bootstrap Icons WOFF2, 134.012 byte isi; Inter/Inter Tight tidak ditandai | Ganti ikon publik dengan SVG yang dipakai; pertahankan font teks yang sudah `swap` |
| P2 | Forced reflow sekitar 115 ms | Laporan hanya memberi lokasi baris 2 kolom 49 dengan URL kosong; fungsi penyebab belum teridentifikasi | Rekam trace terpisah di beranda; jangan menyimpulkan berasal dari progres artikel |
| P3 | Legacy JavaScript: estimasi 10 KiB | Seluruh temuan berasal dari `static.cloudflareinsights.com/beacon.min.js/...` | Evaluasi kebutuhan Cloudflare Web Analytics; perubahan target Vite bukan solusi untuk resource ini |
| Lulus | Optimize DOM size | 476 elemen, kedalaman 11, anak maksimum 28; skor audit 1 | Pertahankan; tidak perlu merombak DOM/peta untuk menanggapi laporan ini |

Estimasi byte pada audit cache dan gambar dapat merujuk resource yang sama. Angkanya tidak boleh dijumlahkan sebagai penghematan total. Umur cache terutama membantu kunjungan ulang; performa kunjungan pertama tetap memerlukan gambar ringan dan jalur render yang lebih cepat.

Laporan production cocok dengan bundle lokal: entry JS publik 5.221 byte isi / 2.518 byte transfer dan chunk bersama 79.227 byte isi / 26.860 byte transfer. CSS dan JS sudah jauh lebih kecil saat transfer dibanding ukuran terurai; jangan menganggap seluruh 172 KB CSS dikirim tanpa kompresi. Resource menggunakan HTTP/2. Verifikasi header encoding saat implementasi, tanpa menjadikan aktivasi kompresi atau HTTP/2 sebagai dugaan perbaikan utama.

### 2.1 Rincian resource gambar yang perlu dikerjakan

Ukuran berikut adalah isi resource, dibulatkan ke KiB. Penghematan adalah estimasi per resource dari audit, bukan hasil implementasi.

| Resource | Ukuran | Estimasi penghematan | Tindakan |
| --- | --- | --- | --- |
| `/images/background/bg.avif` | 712,6 KiB | 548,4 KiB | Kompresi ulang, varian responsif dan crop mobile |
| `/uploads/posts/featured_image_6ac0806d812a3.jpeg` | 281,1 KiB | 274,0 KiB | Konversi WebP dan varian thumbnail; tampil sekitar 112 × 112 CSS px |
| `/uploads/posts/featured_image_6ae773e402d36.jpeg` | 198,8 KiB | 194,6 KiB | Konversi WebP dan varian thumbnail; tampil sekitar 112 × 112 CSS px |
| `/uploads/posts/2026/11/9ce3cb29-47ef-40fb-878a-0e8be27ef6b8-800.webp` | 91,2 KiB | 67,7 KiB | Evaluasi kualitas kompresi dan pilihan varian kartu besar |
| `/uploads/posts/2026/11/05924425-d2d9-4b7a-a30e-7e98ad6de7d5-400.webp` | 24,0 KiB | 19,7 KiB | Evaluasi varian 200/240 px untuk thumbnail kecil dengan DPR yang sesuai |
| `/uploads/settings/site_icon_69731d4858b24.webp` | 6,9 KiB | 6,4 KiB | Optimasi lanjutan; ini ikon aktif, bukan file logo PNG besar lain di repository |

Hero dan dua JPEG lama menyumbang sekitar **1.017 KiB**, atau **91,6%** dari estimasi penghematan gambar. Kerjakan ketiganya lebih dahulu. Jangan menjumlahkan subalasan kompresi dan resize pada satu resource karena penghematannya tumpang tindih. Dua JPEG masih muncul tanpa `srcset` pada markup laporan: fasilitas konversi gambar sudah ada di kode, tetapi resource lama ini belum mendapatkan manfaatnya pada saat audit.

### 2.2 Interpretasi LCP, server, dan beban halaman

- Elemen LCP tercatat sebagai paragraf: “Cabang Dinas Kehutanan Wilayah Trenggalek melindungi, mengelola, dan melestarik…”. Gambar hero tetap besar dan bersaing memakai bandwidth, tetapi bukan elemen LCP yang dipilih pada pengujian ini.
- CSS reveal menerapkan `opacity: 0`, transisi 0,9 detik, dan delay paragraf 120 ms. Ketergantungan tampil pada JS terbukti dari kode; porsi keseluruhan keterlambatan yang disebabkannya tetap perlu diukur melalui perbandingan sebelum/sesudah.
- LCP breakdown berbasis trace: TTFB sekitar 97 ms dan element render delay sekitar 9.199 ms, dengan observed LCP 9,296 detik. Nilai LCP skor **6,937 detik** adalah hasil model `simulate`; kedua kelompok angka tidak boleh dijumlahkan atau disamakan.
- `metrics.timeToFirstByte` model sekitar 636 ms; audit `server-response-time` mencatat respons dokumen 94 ms dan lulus. Nilai ini berbeda definisi/kondisi, sehingga jangan menyebut respons server 94 ms sebagai TTFB mobile model.
- Total transfer sekitar 1,63 MiB dengan 19 request dan 3 font. Font yang benar-benar dimuat: Inter Latin sekitar 71,2 KiB, Inter Tight Latin 43,8 KiB, dan Bootstrap Icons 130,9 KiB. Menghapus deklarasi subset non-Latin saja tidak menghemat unduhan pada pengujian ini.
- Breakdown main thread sekitar 2,37 detik: Style & Layout sekitar 1,09 detik dan Script Evaluation sekitar 481 ms. Ada long task 294 ms pada chunk bersama; tetap ukur walau TBT keseluruhan sudah baik.
- DOM size, HTTP modern, duplicated JavaScript, dan unused JavaScript lulus. Audit unused CSS memperkirakan sekitar 10,7 KiB penghematan transfer, sehingga optimasi CSS tetap relevan tanpa menghapus aturan berdasarkan beranda saja.
- Dependency tree terpanjang sekitar 590 ms melewati Cloudflare Beacon menuju `/cdn-cgi/rum`. Laporan tidak memberi kandidat preconnect tambahan; jangan menambah preconnect tanpa bukti baru.

## 3. Tahap 0 — Rekam baseline yang dapat dibandingkan

Estimasi: 0,5 hari kerja.

- Laporan HTML beranda sudah dibaca dan menjadi baseline satu pengujian. Catat kondisi login, bahasa, status consent, viewport aktif Device Mode, serta versi browser ketika mengulang audit.
- Uji `/`, `/berita`, satu artikel dengan banyak gambar, `/tentang-kami`, dan `/kontak`. Gunakan mobile dan desktop, dengan profil awal pengguna sebagai acuan utama.
- Jalankan minimal tiga kali per profil dengan cache browser kosong; gunakan median. Uji kunjungan ulang secara terpisah. Catat apakah cache CDN hangat atau dingin agar perbandingan setara.
- Catat FCP, LCP, TBT, CLS, TTFB, elemen LCP, empat bagian waktu LCP, total transfer, request, dan long task terbesar.
- Ekspor waterfall/HAR serta trace untuk render-blocking, forced reflow, dan network dependency tree.
- Inventaris URL gambar beserta ukuran intrinsik, ukuran tampil, DPR, dan varian yang dipilih browser.
- Periksa header aset dari domain publik dan dari origin: `Cache-Control`, `Content-Encoding`, `Vary`, serta status cache Cloudflare jika tersedia.

Hasil: tabel baseline berulang per halaman dan trace tambahan untuk keterlambatan tampil/reflow. TTL 0 pada dua aset `/images/` sudah terbukti dari laporan saat audit. Pemeriksaan header langsung dari sesi ini sebelumnya gagal karena resolusi DNS; kondisi header production terkini belum terverifikasi. Kegagalan ini tidak membuktikan situs sedang bermasalah.

## 4. Tahap 1 — Gambar dan cache aset

Estimasi: 1–1,5 hari kerja. Dampak yang diharapkan: pengurangan transfer dan percepatan pemuatan konten utama.

### 4.1 Hero dan gambar statis

- Buat varian hero, misalnya lebar 640, 960, 1440, dan 1920 px; tetapkan ukuran akhir berdasarkan rasio hero, viewport, DPR, dan kualitas visual.
- Evaluasi crop khusus mobile karena hero tinggi penuh memakai `object-cover`; varian berdasarkan lebar saja dapat menghasilkan gambar kurang tajam atau pemborosan pada layar portrait.
- Gunakan `<picture>` jika memerlukan crop berbeda, dengan `srcset`/`sizes` yang sesuai. Pertahankan AVIF/WebP berdasarkan hasil kompresi, bukan mengganti format tanpa pengukuran.
- Anggaran awal hero: maksimal sekitar 150 KiB untuk varian mobile dan 300 KiB untuk desktop. Sesuaikan setelah pemeriksaan kualitas; ini bukan hasil yang sudah dicapai.
- Pertahankan pemuatan eager dan `fetchpriority="high"` untuk gambar yang benar-benar kritis. Jangan memberi prioritas tinggi ke seluruh gambar.
- Tambahkan preload hanya bila waterfall menunjukkan penemuan resource terlambat. Preload harus memilih varian yang sama dengan `<picture>`/`srcset` agar tidak mengunduh dua gambar.
- Terapkan pada pemakaian `bg.avif` di beranda, berita, dan layout autentikasi; tinjau juga `bg-1.webp` dan `gedung-cdk.webp`.
- Ikon aktif yang dipakai nav/footer sudah diketahui: `site_icon_69731d4858b24.webp`, sekitar 6,9 KiB. Optimasi ini berada setelah hero dan foto berita; jangan mengalokasikan pekerjaan ke logo PNG besar yang tidak muncul di request laporan.

### 4.2 Gambar artikel dan stabilitas layout

Optimasi artikel sudah tersedia melalui `ImageService`: WebP maksimal 1600 px, varian 800/400 px, helper `image_srcset()`, lazy loading konten, serta perintah `posts:optimize-images`. Gunakan alur yang sudah ada.

- Jalankan pemeriksaan `posts:optimize-images --dry-run --featured` di lingkungan server; pastikan dua file JPEG pada tabel 2.1 dan artikel terkait tercakup sebelum konversi.
- Bila ditemukan kebutuhan konversi, siapkan backup database/gambar, lalu jalankan konversi terkontrol dan periksa URL lama/baru.
- Pastikan file varian benar-benar tersedia; helper saat ini kembali ke sumber asli jika varian tidak ada.
- Sesuaikan `sizes` dengan lebar kartu yang sebenarnya, termasuk thumbnail kecil pada beranda. Evaluasi varian 200/240 px bersama varian 400/800/1600 px, dengan perubahan `FEATURED_VARIANTS` dan helper yang konsisten; thumbnail 112 CSS px pada DPR 1,75 membutuhkan sekitar 196 piksel sumber.
- Tambahkan dimensi intrinsik `width`/`height` atau rasio yang benar pada gambar utama dan isi artikel untuk mengurangi pergeseran layout. Ambil dimensi saat pemrosesan gambar atau simpan metadata agar tidak menambah pembacaan file berulang pada setiap request.
- Pertahankan lazy loading untuk gambar di bawah layar; perlakuan gambar di layar pertama ditentukan oleh trace LCP.

### 4.3 Cache Nginx dan Cloudflare

| Kelompok | Kebijakan yang direncanakan | Penggantian aset |
| --- | --- | --- |
| `/build/assets/` dengan nama hash | Pertahankan `public, max-age=31536000, immutable` | Nama hash baru dari Vite |
| Gambar statis `/images/` dengan nama tetap | `public, max-age=2592000` sebagai kebijakan awal | Ubah URL/nama saat isi berubah; purge CDN bila perlu |
| Gambar statis yang diberi versi/hash | Dapat memakai satu tahun dan `immutable` | Wajib URL baru ketika isi berubah |
| `/uploads/` | Pertahankan 30 hari; pastikan URL berubah saat isi diganti | Gunakan nama unik yang sudah tersedia |
| HTML dan respons bersesi | Tidak termasuk aturan cache aset statis | Evaluasi terpisah bila kelak memerlukan cache halaman |

- Tambahkan aturan spesifik `/images/` pada `docker/nginx/default.conf`; jaga agar urutan `location` tidak menimpa aturan build/upload dan request aset hilang tetap 404.
- Pastikan respons tidak memiliki `Cache-Control` ganda yang bertentangan dari reverse proxy atau Cloudflare.
- Verifikasi header Gzip/Brotli pada HTML, CSS, JS, dan SVG di jalur publik. CSS pada laporan sudah sekitar 29 KB transfer dari 172 KB isi, dan HTTP/2 sudah aktif; ini pemeriksaan konsistensi, bukan alasan menganggap kompresi belum ada.
- Hindari kompresi ulang AVIF/WebP/WOFF2. Pastikan cache membedakan encoding ketika diperlukan.
- Cloudflare Beacon sudah teridentifikasi sebagai sumber legacy JavaScript; `email-decode.min.js` ikut tercatat pada render-blocking. TTL resource yang dikelola Cloudflare tidak dapat dibereskan hanya melalui aturan Nginx aplikasi. Evaluasi kebutuhan script dan pengaturan Cloudflare secara terpisah; jika email obfuscation diubah, tautan dan tampilan alamat email harus tetap bekerja.

Penerimaan: hero memakai varian tepat pada mobile/desktop, kualitas tetap baik, aset `/images/` memiliki TTL, kunjungan ulang menggunakan cache, tidak ada gambar rusak atau aset lama yang tertahan akibat URL yang tidak berubah.

## 5. Tahap 2 — Jalur render, font, dan LCP

Estimasi: 1–1,5 hari kerja.

- Kerjakan perubahan tampilan awal hero sebagai paket pertama setelah baseline: tampilkan judul, paragraf, CTA dan statistik tanpa `data-reveal` yang menunggu JS. Bandingkan FCP/LCP/Speed Index sebelum menggabungkan perubahan lain. Reveal bagian bawah halaman dapat dipertahankan.
- Periksa bundle CSS publik dengan Coverage dan breakdown resource. Pemisahan `public.css/public.js` dari aset admin sudah ada; pertahankan pemisahan ini. Penghematan unused CSS sekitar 10,7 KiB perlu divalidasi pada semua halaman publik, bahasa, dan keadaan aksesibilitas.
- Ganti impor seluruh Bootstrap Icons pada halaman publik dengan SVG ikon yang dipakai. Pertahankan label tombol/tautan dan `aria-hidden` untuk ikon dekoratif. Ikon admin dapat tetap mengikuti jalurnya sendiri.
- Jika penggantian SVG bertahap, lakukan penyesuaian `font-display` melalui kode aplikasi/build yang terkelola; jangan mengedit `node_modules`. Periksa tampilan fallback agar tidak muncul karakter ikon yang salah.
- Inter dan Inter Tight sudah `font-display: swap`. Laporan hanya memuat subset Latin untuk keduanya. Pengurangan bobot/ukuran font dapat dievaluasi, tetapi penghapusan subset non-Latin dari CSS tidak boleh diklaim menghemat transfer font pada pengujian ini. Dukungan karakter ID/EN dan font aksesibilitas harus tetap bekerja.
- Jika diperlukan, preload hanya satu atau dua font yang dipakai pada konten awal; referensikan URL hasil build, bukan nama file hash yang ditulis manual.
- Konfirmasikan ulang elemen LCP setelah hero langsung terlihat; kandidat LCP bisa berubah. Jangan berasumsi elemen LCP selalu gambar hero atau selalu paragraf yang sama.
- Ukur ulang animasi hero dan parallax. Kurangi pekerjaan animasi pada mobile jika trace menunjukkan beban render, dengan tetap menghormati `prefers-reduced-motion` dan preferensi aksesibilitas.
- Entry Vite menggunakan module script; jangan menambahkan `async` secara massal atau mengubah urutan inisialisasi Alpine.
- Critical CSS untuk area awal menjadi opsi lanjutan jika CSS masih terbukti mendominasi jalur kritis. Pertahankan style dasar agar tidak terjadi kilatan halaman tanpa style atau CLS.

File utama: `resources/css/public.css`, `resources/js/public.js`, `resources/views/public/layouts/app.blade.php`, `resources/views/public/pages/beranda.blade.php`, serta partial publik yang menggunakan ikon.

Penerimaan: konten hero terlihat sebelum inisialisasi animasi; ikon, menu, bahasa, focus trap dan panel aksesibilitas berfungsi; resource penghambat render berkurang dan LCP membaik pada pengujian setara.

## 6. Tahap 3 — JavaScript, reflow, DOM, dan server

Estimasi: 0,5–1 hari kerja, berdasarkan hasil trace setelah tahap utama.

- Identifikasi fungsi/file yang memicu forced reflow sekitar 115 ms di beranda. Laporan hanya memberi URL kosong dengan lokasi baris 2 kolom 49. Navbar dan inisialisasi Alpine menjadi area yang perlu diprofilkan, bukan penyebab yang sudah terbukti. Indikator progres artikel berada di halaman lain sehingga tidak dapat dijadikan penjelasan audit beranda ini.
- Satukan update scroll ke satu callback `requestAnimationFrame`, batasi pengukuran geometri, dan pisahkan pembacaan layout dari perubahan style. `passive: true` saja tidak menghilangkan reflow.
- Jika audit artikel terpisah menunjukkan biaya progres baca, pertimbangkan `transform: scaleX()` dibanding perubahan `width`. Cache pengukuran jika valid dan hitung ulang ketika ukuran konten berubah, termasuk setelah gambar/font selesai dimuat.
- Gunakan IntersectionObserver untuk perubahan keadaan yang cocok, misalnya batas nav; kurangi perubahan ukuran layout saat scroll jika profil menunjukkan masalah.
- `komentarChat` saat ini diimpor di entry publik untuk semua halaman. Pemisahan entry artikel bersifat lanjutan karena unused JavaScript lulus dan TBT sudah 100 ms. Bila dilakukan, registrasi komponen harus selesai sebelum Alpine memproses markup komentar.
- Temuan legacy JavaScript 10.475 byte berasal dari Cloudflare Beacon, bukan bundle Vite. Catat sebagai keputusan penggunaan analytics/provider; jangan menurunkan kompatibilitas browser aplikasi demi audit resource pihak ketiga.
- DOM beranda sudah lulus: 476 elemen, kedalaman 11, anak maksimum 28. Tidak ada pekerjaan merombak peta atau struktur DOM tanpa bukti tambahan.
- Respons server awal lulus pada laporan; cache backend tambahan bukan prioritas awal. Daftar berita sudah memilih kolom terbatas dan melakukan eager loading kategori. `SmartHutService::summary()` sudah membaca cache/snapshot, bukan memanggil API eksternal saat request halaman.
- Bila TTFB masih tinggi, periksa query/settings, driver cache, dan beban server. Cache data harus memiliki invalidasi saat artikel/pengaturan diperbarui dan mempertimbangkan bahasa. Hindari cache HTML bersama untuk halaman yang memuat sesi, CSRF, consent, atau identitas komentator.
- Pastikan konfigurasi production memakai debug nonaktif, cache Laravel yang sesuai, dan OPcache aktif. OPcache sudah dikonfigurasi di `docker/php/php.ini`; verifikasi konfigurasi efektif sebelum mengubahnya.

## 7. Urutan pelaksanaan dan rilis

| Urutan | Paket pekerjaan | Selesai ketika |
| --- | --- | --- |
| 0 | Ulangi baseline yang sudah diketahui | Median pengujian dan trace keterlambatan awal tercatat |
| 1 | Hero langsung terlihat, dari bagian 5 | Paragraf LCP tidak menunggu reveal; bandingkan metrik secara terpisah |
| 2 | Hero responsif dan dua JPEG lama, dari bagian 4 | Tiga resource penyumbang 91,6% potensi penghematan gambar sudah ditangani |
| 3 | Cache `/images/`, SVG ikon dan CSS | Header benar, transfer font/CSS berkurang dan ikon tetap aksesibel |
| 4 | Reflow dan pengaturan Cloudflare sesuai bukti | Sumber reflow jelas; keputusan analytics/email terdokumentasi |
| 5 | Uji regresi dan Lighthouse ulang | Target terukur atau hambatan tersisa terdokumentasi |

Estimasi keseluruhan: **4–6 hari kerja**, termasuk verifikasi dan penyesuaian. Laporan lengkap sudah tersedia; estimasi masih bergantung pada lingkungan staging, konfigurasi proxy/Cloudflare, ketersediaan gambar asli, serta hasil pengukuran ulang paket pertama.

Pisahkan perubahan menjadi commit yang dapat ditinjau: tampilan awal hero, gambar, cache server, CSS/font ikon, lalu reflow/JS bila perlu. Uji tiap paket sebelum paket selanjutnya agar dampak dapat dibedakan. Urutan tabel di atas menjadi urutan pelaksanaan meskipun rincian teknis dikelompokkan berdasarkan area.

Panduan rilis Docker setelah implementasi siap:

1. Build melalui service `node` dengan `npm ci` dan `npm run build`, atau gunakan artefak build yang telah divalidasi.
2. Unggah gambar varian dan seluruh aset build sebelum HTML baru mengarah ke sana; jaga aset hash lama selama transisi bila diperlukan.
3. Jalankan `docker compose exec nginx nginx -t` sebelum `docker compose exec nginx nginx -s reload` untuk perubahan konfigurasi Nginx.
4. Perbarui cache konfigurasi/view Laravel sesuai perubahan dan periksa `APP_DEBUG=false`. Tidak ada perubahan database yang diperlukan untuk cache statis.
5. Jika ada konversi artikel lama, lakukan sebagai pekerjaan tersendiri dengan backup dan pemeriksaan hasil; jangan digabung otomatis ke setiap deploy.
6. Verifikasi URL publik melalui proxy/Cloudflare. Purge hanya URL yang relevan bila ada aset yang diganti dengan URL sama.
7. Ulangi profil Lighthouse baseline dan pemeriksaan fungsi utama.

Rollback: kembalikan commit/aset yang terdampak, pulihkan konfigurasi Nginx sebelumnya lalu validasi dan reload, bangun ulang cache Laravel yang relevan, dan perbarui cache CDN untuk URL yang terpengaruh. Simpan gambar asli dan backup konversi sampai hasil diterima.

## 8. Checklist penerimaan

- [ ] Laporan sebelum/sesudah mencatat URL, mode, versi Lighthouse, kondisi consent/login, cache, dan median minimal tiga pengujian.
- [ ] Performance memenuhi target atau sisa hambatan dan hasil aktual dijelaskan tanpa mengklaim keberhasilan.
- [ ] FCP/LCP/TBT/CLS dibandingkan dengan baseline; tidak hanya skor agregat.
- [ ] Kategori Accessibility, Best Practices, dan SEO tetap 100 pada profil yang sama.
- [ ] Hero dan foto tampil tajam pada mobile/desktop; crop, gradasi, ukuran kartu dan tata letak berita tetap sesuai desain.
- [ ] Tidak ada unduhan ganda akibat preload, varian hilang, ikon rusak, atau pergeseran layout baru.
- [ ] Menu mobile, bahasa ID/EN, keyboard/focus, reduced motion, panel aksesibilitas, form kontak, dan komentar tetap berfungsi.
- [ ] Respons publik memperlihatkan cache/kompresi yang direncanakan; aset yang diperbarui langsung tampil melalui URL baru atau invalidasi yang benar.
- [ ] Tidak ada data bersesi yang masuk ke cache publik bersama.

## 9. Referensi teknis

- Sumber baseline: [cdktrenggalek.dishut.jatimprov.go.id-20261205T192451.html](https://chatgpt.com/library?file_id=libfile_80158d070f348191acb6a2a11c813472&account_id=personal), audit 5 Desember 2026 pukul 19.24.51 WIB.
- [Chrome — Use efficient cache lifetimes](https://developer.chrome.com/docs/performance/insights/cache)
- [Chrome — Improve image delivery](https://developer.chrome.com/docs/performance/insights/image-delivery)
- [Chrome — Render-blocking requests](https://developer.chrome.com/docs/performance/insights/render-blocking)
- [web.dev — Optimize Largest Contentful Paint](https://web.dev/articles/optimize-lcp)
- Dokumentasi internal: `docs/image-optimization.md`, `docs/upgrade-laravel-13.md`, dan `docs/smart-hut-integration.md`.
