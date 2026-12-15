# PR SOCIAL COMPANION

Dashboard Flask yang responsif untuk Android. Versi awal ini bersifat **read-only**:
- Memeriksa endpoint health PR.SOCIAL.
- Membaca daftar layanan dari `GET /services`.
- Menampilkan status konfigurasi token tanpa pernah mengirim token ke browser.

## Jalankan lokal
1. `python -m venv .venv`
2. Aktifkan virtual environment.
3. `pip install -r requirements.txt`
4. Atur environment variable `PR_SOCIAL_API_TOKEN`.
5. `python app.py`

## Deploy ke Render
1. Upload isi folder ini ke repository GitHub.
2. Di Render pilih New > Web Service dan hubungkan repository.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Tambahkan Environment Variable:
   - `PR_SOCIAL_API_BASE` = `https://api.pr.social/api/v1`
   - `PR_SOCIAL_API_TOKEN` = token PR.SOCIAL (rahasia)
6. Deploy.

Jangan menaruh token di file HTML, JavaScript, repository publik, atau chat.
Jangan commit file `.env`.

## Catatan fitur
Grafik pendapatan, riwayat tugas, dan kontrol worker belum diaktifkan karena perlu endpoint dan alur API yang tepat. Versi ini tidak membuat like/follow otomatis dan tidak mengirim laporan tugas.
