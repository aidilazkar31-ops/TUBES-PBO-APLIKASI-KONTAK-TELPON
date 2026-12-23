<<<<<<< HEAD
# TUBES-PBO-APLIKASI-KONTAK-TELPON
=======
# Contact Management System

Aplikasi web untuk menyimpan dan mengatur kontak. Aplikasi memakai Python, Flask, dan MySQL.

## 1. Fungsi aplikasi

- **Dashboard** menampilkan total kontak, jumlah Active, dan jumlah Inactive.
- **Contacts** menampilkan daftar kontak. Anda dapat menambah, mengubah, menghapus, mencari, dan memfilter kontak.
- **Activity** menampilkan riwayat perubahan kontak.
- **Settings** mengatur profil dan tampilan awal. Halaman ini juga menampilkan status koneksi database.

| Dashboard | Contacts |
|---|---|
| ![Dashboard](docs/dashboard.jpg) | ![Contacts](docs/contacts.jpg) |
| ![Form](docs/form.jpg) | ![Filter dan kartu](docs/filter-kartu.jpg) |

## 2. Struktur folder

```
contact_management/
├── main.py               ContactApp: class utama dan alamat web
├── database.py           BaseDatabase, Database, DatabaseConfig
├── contact.py            Person, Contact, dan validasi data
├── contact_manager.py    ContactManager: CRUD, search, filter
├── dashboard.py          Dashboard: statistik
├── base_page.py          BasePage: class abstrak untuk halaman
├── pages.py              ContactsPage, ActivityPage, SettingsPage
├── api.py                Endpoint JSON untuk tambah, edit, hapus
├── settings.py           AppSettings: baca dan simpan config.json
├── requirements.txt
├── database/
│   └── contact_management.sql
├── templates/            Halaman HTML
├── assets/               css, js, dan icons
├── tests/test_crud.py    Uji otomatis
└── .vscode/launch.json   Konfigurasi tombol F5
```

## 3. Instalasi di Windows dengan VS Code

Siapkan tiga program ini:

- Python 3.10 atau lebih baru. Saat instalasi, centang **Add Python to PATH**.
- MySQL Server 8, atau XAMPP.
- Visual Studio Code dengan ekstensi **Python**.

Lalu ikuti langkah ini:

1. Di VS Code, pilih **File > Open Folder**. Pilih folder `contact_management`.
2. Buka **Terminal > New Terminal**.
3. Buat lingkungan Python:

   ```
   python -m venv .venv
   ```

4. Pasang library:

   ```
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

5. Tekan `Ctrl+Shift+P`, lalu pilih **Python: Select Interpreter**. Pilih interpreter di folder `.venv`.

## 4. Hubungkan aplikasi dengan MySQL

1. Jalankan MySQL. Di XAMPP, klik **Start** pada baris MySQL.
2. Jalankan aplikasi satu kali. Aplikasi membuat file `config.json`.
3. Buka `config.json`, lalu isi data koneksi:

   ```json
   "database": {
     "host": "127.0.0.1",
     "port": 3306,
     "user": "root",
     "password": "",
     "database": "contact_management"
   }
   ```

   Password awal XAMPP kosong. Pada MySQL Server, isi password dari proses instalasi.
4. Buka aplikasi di browser, lalu klik **Buat database**. Aplikasi menjalankan `database/contact_management.sql`.

Anda juga dapat menjalankan file SQL itu sendiri di phpMyAdmin (menu **Import**) atau MySQL Workbench. File itu membuat database, dua tabel, dan 12 kontak contoh.

`config.json` menyimpan password sebagai teks biasa. Jangan bagikan file ini. File `.gitignore` sudah mengecualikannya dari Git.

## 5. Jalankan aplikasi

Tekan **F5** di VS Code. Browser terbuka otomatis. Anda juga dapat memakai terminal:

```
.venv\Scripts\python main.py
```

Lalu buka <http://127.0.0.1:8000>. Tekan `Ctrl+C` di terminal untuk menghentikan aplikasi.

Aplikasi ini hanya dapat dibuka dari komputer yang sama, karena aplikasi belum memiliki login.

## 6. Hubungan antar-class

```
ContactApp ──membuat──> AppSettings ──berisi──> DatabaseConfig
    │                                                │
    ├──membuat──> Database (turunan BaseDatabase) <──┘
    │                 ▲
    ├──membuat──> ContactManager ──mengolah──> Contact (turunan Person)
    │                 ▲
    ├──mendaftarkan──> Dashboard, ContactsPage, ActivityPage, SettingsPage
    │                  (semua turunan BasePage)
    └──mendaftarkan──> ContactApi, SettingsApi, DatabaseApi
```

Contoh alur tambah kontak:

1. JavaScript mengirim isi form ke `ContactApi.post()`.
2. `Contact.from_form()` memeriksa data dan membuat object `Contact`.
3. `ContactManager.add_contact()` menyusun query.
4. `Database.execute()` menjalankan query di MySQL.
5. JavaScript memuat daftar terbaru tanpa memuat ulang halaman.

## 7. Penerapan OOP

| Konsep | Lokasi | Penerapan |
|---|---|---|
| Class dan Object | `contact.py` | `Contact` adalah class. Setiap baris tabel menjadi satu object melalui `Contact.from_row()`. |
| Encapsulation | `contact.py`, `database.py` | Atribut seperti `__email` dan `__connection` bersifat private. Nilai email hanya berubah melalui setter yang memeriksa format. `id` hanya dapat dibaca. |
| Inheritance | `contact.py`, `dashboard.py`, `pages.py` | `Contact` mewarisi `Person`. `Dashboard` dan tiga halaman lain mewarisi `BasePage`. |
| Polymorphism | `main.py`, `base_page.py` | `BasePage.dispatch_request()` memanggil `get_context()`. Setiap halaman menjalankan versinya sendiri. |
| Abstraction | `database.py`, `contact.py`, `base_page.py` | `BaseDatabase`, `Person`, dan `BasePage` adalah class abstrak (ABC). Class ini menentukan method wajib dan tidak dapat menjadi object langsung. |

## 8. Uji setiap fitur

| Fitur | Langkah | Hasil yang benar |
|---|---|---|
| Create | Klik **Tambah kontak**, isi form, klik **Simpan kontak** | Kontak muncul di daftar. Jumlah kontak bertambah 1. |
| Validasi | Simpan form kosong | Pesan merah muncul di bawah Nama, Email, dan Nomor telepon. |
| Read | Buka **Contacts** | Semua kontak tampil, 10 kontak per halaman. |
| Update | Klik **Edit**, ubah jabatan, simpan | Baris langsung berubah. |
| Delete | Klik **Delete**, lalu klik **Hapus kontak** | Kontak hilang. Tombol **Batal** tidak menghapus data. |
| Search | Ketik `nusantara` | Andi Pratama dan Yoga Saputra tampil. |
| Filter | Klik **Filter**, pilih Inactive | Tiga kontak contoh tampil. |
| Dashboard | Buka **Dashboard** setelah perubahan | Angka dan aktivitas sudah baru. |

Periksa data langsung di MySQL dengan query ini:

```sql
SELECT * FROM contact_management.contacts ORDER BY id DESC;
```

Jalankan uji otomatis dengan perintah ini. Uji memakai database terpisah `contact_management_test`, lalu menghapusnya.

```
.venv\Scripts\python -m unittest discover tests
```

## 9. Solusi masalah

| Pesan | Penyebab | Solusi |
|---|---|---|
| Server MySQL tidak merespons | MySQL belum jalan, atau port salah | Jalankan MySQL. Periksa `host` dan `port` di `config.json`. |
| MySQL menolak pengguna | User atau password salah | Perbaiki `user` dan `password` di `config.json`. |
| Database belum siap | Database atau tabel belum ada | Klik **Buat database**. |
| `No module named 'flask'` | VS Code memakai interpreter lain | Pilih interpreter `.venv`, lalu ulangi langkah pemasangan library. |
| Port 8000 sudah dipakai | Program lain memakai port itu | Di PowerShell, jalankan `$env:PORT=8080; .venv\Scripts\python main.py`. |
>>>>>>> dc5f3cb (Initial commit)
