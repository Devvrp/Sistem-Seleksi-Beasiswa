
import tkinter as tk
from tkinter import messagebox, simpledialog
import csv
import hashlib
import hmac
import math
import re
import secrets


class AplikasiBeasiswa:
    def __init__(self):
        self.FILE_PENGGUNA = "pengguna.txt"
        self.FILE_SISWA = "siswa.txt"

        self.REGEX_EMAIL = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        self.BATAS_IPK_BEASISWA = 3.5
        self.BATAS_PENGHASILAN_BEASISWA = 5_000_000
        self.MIN_PASSWORD = 8

        self.ADMIN_USERNAME = "admin"
        self.ADMIN_PASSWORD = "admin123"

    def validasi_email(self, email):
        return re.fullmatch(self.REGEX_EMAIL, email) is not None

    def konversi_angka(self, nilai):
        try:
            angka = float(str(nilai).strip().replace(",", "."))

            if not math.isfinite(angka):
                return None

            return angka

        except (ValueError, TypeError):
            return None

    def validasi_input_angka(self, nilai):
        return self.konversi_angka(nilai) is not None

    def validasi_data_siswa(self, ipk, penghasilan):
        ipk = self.konversi_angka(ipk)
        penghasilan = self.konversi_angka(penghasilan)

        if ipk is None or penghasilan is None:
            messagebox.showerror(
                "Kesalahan",
                "IPK dan penghasilan harus berupa angka."
            )
            return None

        if not 0 <= ipk <= 4:
            messagebox.showerror(
                "Kesalahan",
                "IPK harus berada di antara 0 sampai 4."
            )
            return None

        if penghasilan < 0:
            messagebox.showerror(
                "Kesalahan",
                "Penghasilan tidak boleh bernilai negatif."
            )
            return None

        return ipk, penghasilan

    def buat_hash_password(self, password):
        salt = secrets.token_hex(16)

        hasil_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            200_000
        ).hex()

        return f"pbkdf2_sha256${salt}${hasil_hash}"

    def verifikasi_password(self, password, password_tersimpan):
        bagian = password_tersimpan.split("$")

        if (
            len(bagian) == 3
            and bagian[0] == "pbkdf2_sha256"
        ):
            salt = bagian[1]
            hash_asli = bagian[2]

            hash_input = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt.encode("utf-8"),
                200_000
            ).hex()

            return hmac.compare_digest(hash_input, hash_asli)

        return hmac.compare_digest(password, password_tersimpan)

    def baca_dari_file(self, filename):
        data = []

        try:
            with open(filename, "r", encoding="utf-8", newline="") as file:
                reader = csv.reader(file)
                data = [baris for baris in reader if baris]

        except FileNotFoundError:
            try:
                with open(filename, "w", encoding="utf-8", newline=""):
                    pass
            except OSError as e:
                messagebox.showerror(
                    "Kesalahan",
                    f"Gagal membuat file: {e}"
                )

        except OSError as e:
            messagebox.showerror(
                "Kesalahan",
                f"Gagal membaca file: {e}"
            )

        return data

    def tulis_ke_file(self, filename, data):
        try:
            with open(filename, "a", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(data)

            return True

        except OSError as e:
            messagebox.showerror(
                "Kesalahan",
                f"Gagal menulis file: {e}"
            )
            return False

    def simpan_semua_data(self, filename, data):
        try:
            with open(filename, "w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerows(data)

            return True

        except OSError as e:
            messagebox.showerror(
                "Kesalahan",
                f"Gagal menyimpan file: {e}"
            )
            return False

    def cari_pengguna(self, username):
        pengguna = self.baca_dari_file(self.FILE_PENGGUNA)

        for user in pengguna:
            if (
                len(user) >= 3
                and user[0].casefold() == username.casefold()
            ):
                return user

        return None

    def cari_siswa(self, user_id):
        siswa = self.baca_dari_file(self.FILE_SISWA)

        for indeks, data in enumerate(siswa):
            if (
                len(data) >= 3
                and data[0].casefold() == user_id.casefold()
            ):
                return indeks, data

        return None, None

    def registrasi(self):
        username = simpledialog.askstring(
            "Registrasi",
            "Nama Pengguna:"
        )

        if username is None:
            return

        username = username.strip()

        if not username:
            return messagebox.showwarning(
                "Peringatan",
                "Nama pengguna tidak boleh kosong."
            )

        if username.casefold() == self.ADMIN_USERNAME:
            return messagebox.showerror(
                "Kesalahan",
                "Nama pengguna tersebut tidak dapat digunakan."
            )

        password = simpledialog.askstring(
            "Registrasi",
            "Kata Sandi:",
            show="*"
        )

        if password is None or not password:
            return messagebox.showwarning(
                "Peringatan",
                "Registrasi dibatalkan."
            )

        if len(password) < self.MIN_PASSWORD:
            return messagebox.showerror(
                "Kesalahan",
                f"Kata sandi minimal {self.MIN_PASSWORD} karakter."
            )

        email = simpledialog.askstring(
            "Registrasi",
            "Email:"
        )

        if email is None:
            return

        email = email.strip().lower()

        if not self.validasi_email(email):
            return messagebox.showerror(
                "Kesalahan",
                "Format email tidak valid."
            )

        pengguna = self.baca_dari_file(self.FILE_PENGGUNA)

        for user in pengguna:
            if len(user) >= 3:
                if user[0].casefold() == username.casefold():
                    return messagebox.showerror(
                        "Kesalahan",
                        "Nama pengguna sudah terdaftar."
                    )

                if user[2].casefold() == email.casefold():
                    return messagebox.showerror(
                        "Kesalahan",
                        "Email sudah terdaftar."
                    )

        data_pengguna = [
            username,
            self.buat_hash_password(password),
            email
        ]

        if self.tulis_ke_file(self.FILE_PENGGUNA, data_pengguna):
            messagebox.showinfo(
                "Sukses",
                "Registrasi berhasil!"
            )

    def login(self):
        username = simpledialog.askstring(
            "Login",
            "Nama Pengguna:"
        )

        if username is None or not username.strip():
            return messagebox.showwarning(
                "Peringatan",
                "Login dibatalkan."
            )

        username = username.strip()

        password = simpledialog.askstring(
            "Login",
            "Kata Sandi:",
            show="*"
        )

        if password is None or not password:
            return messagebox.showwarning(
                "Peringatan",
                "Login dibatalkan."
            )

        if (
            username.casefold() == self.ADMIN_USERNAME
            and password == self.ADMIN_PASSWORD
        ):
            self.dashboard_admin()
            return

        pengguna = self.baca_dari_file(self.FILE_PENGGUNA)

        for user in pengguna:
            if len(user) < 3:
                continue

            if user[0].casefold() == username.casefold():

                if self.verifikasi_password(password, user[1]):

                    if not user[1].startswith("pbkdf2_sha256$"):
                        user[1] = self.buat_hash_password(password)
                        self.simpan_semua_data(
                            self.FILE_PENGGUNA,
                            pengguna
                        )

                    self.dashboard_siswa(user[0])
                    return

        messagebox.showerror(
            "Kesalahan",
            "Nama pengguna atau kata sandi salah."
        )

    def lupa_password(self):
        email = simpledialog.askstring(
            "Lupa Password",
            "Masukkan Email:"
        )

        if email is None or not email.strip():
            return messagebox.showwarning(
                "Peringatan",
                "Proses dibatalkan."
            )

        email = email.strip().lower()

        pengguna = self.baca_dari_file(self.FILE_PENGGUNA)

        for user in pengguna:
            if len(user) >= 3 and user[2].casefold() == email.casefold():

                password_baru = simpledialog.askstring(
                    "Reset Password",
                    "Masukkan Kata Sandi Baru:",
                    show="*"
                )

                if password_baru is None or not password_baru:
                    return

                if len(password_baru) < self.MIN_PASSWORD:
                    return messagebox.showerror(
                        "Kesalahan",
                        f"Kata sandi minimal {self.MIN_PASSWORD} karakter."
                    )

                user[1] = self.buat_hash_password(password_baru)

                if self.simpan_semua_data(
                    self.FILE_PENGGUNA,
                    pengguna
                ):
                    messagebox.showinfo(
                        "Sukses",
                        "Kata sandi berhasil diperbarui."
                    )

                return

        messagebox.showerror(
            "Kesalahan",
            "Email tidak ditemukan."
        )

    def dashboard_admin(self):
        admin_window = tk.Toplevel()
        admin_window.title("Dashboard Admin")
        admin_window.geometry("350x260")
        admin_window.resizable(False, False)

        tk.Label(
            admin_window,
            text="Dashboard Admin",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        tk.Button(
            admin_window,
            text="Lihat Kelayakan Beasiswa",
            command=self.lihat_kelayakan_beasiswa
        ).pack(fill=tk.X, padx=30, pady=5)

        tk.Button(
            admin_window,
            text="Kelola Data Siswa",
            command=self.kelola_siswa
        ).pack(fill=tk.X, padx=30, pady=5)

        tk.Button(
            admin_window,
            text="Keluar",
            command=admin_window.destroy
        ).pack(fill=tk.X, padx=30, pady=5)

    def dashboard_siswa(self, siswa_id):
        siswa_window = tk.Toplevel()
        siswa_window.title("Dashboard Siswa")
        siswa_window.geometry("350x220")
        siswa_window.resizable(False, False)

        tk.Label(
            siswa_window,
            text="Dashboard Siswa",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        tk.Label(
            siswa_window,
            text=f"Selamat datang, {siswa_id}",
            font=("Arial", 10)
        ).pack(pady=5)

        tk.Button(
            siswa_window,
            text="Masukkan / Perbarui Data",
            command=lambda: self.masukkan_data_siswa(siswa_id)
        ).pack(fill=tk.X, padx=30, pady=5)

        tk.Button(
            siswa_window,
            text="Keluar",
            command=siswa_window.destroy
        ).pack(fill=tk.X, padx=30, pady=5)

    def lihat_kelayakan_beasiswa(self):
        siswa = self.baca_dari_file(self.FILE_SISWA)
        siswa_layak = []

        for data in siswa:
            if len(data) < 3:
                continue

            ipk = self.konversi_angka(data[1])
            penghasilan = self.konversi_angka(data[2])

            if ipk is None or penghasilan is None:
                continue

            if (
                ipk >= self.BATAS_IPK_BEASISWA
                and penghasilan <= self.BATAS_PENGHASILAN_BEASISWA
            ):
                format_penghasilan = (
                    f"{int(penghasilan):,}".replace(",", ".")
                )

                siswa_layak.append(
                    f"ID Pengguna: {data[0]}\n"
                    f"IPK: {ipk:.2f}\n"
                    f"Penghasilan: Rp{format_penghasilan}"
                )

        if siswa_layak:
            info_siswa = "\n\n".join(siswa_layak)
        else:
            info_siswa = "Tidak ada siswa yang memenuhi syarat."

        messagebox.showinfo(
            "Kelayakan Beasiswa",
            info_siswa
        )

    def kelola_siswa(self):
        aksi = simpledialog.askstring(
            "Kelola Siswa",
            "Pilih aksi:\n"
            "- tambah\n"
            "- edit\n"
            "- hapus"
        )

        if aksi is None or not aksi.strip():
            return

        aksi = aksi.strip().lower()

        if aksi == "tambah":
            self.tambah_siswa()

        elif aksi == "edit":
            self.edit_siswa()

        elif aksi == "hapus":
            self.hapus_siswa()

        else:
            messagebox.showerror(
                "Kesalahan",
                "Aksi tidak valid. Pilih tambah, edit, atau hapus."
            )

    def tambah_siswa(self):
        user_id = simpledialog.askstring(
            "Tambah Siswa",
            "ID Pengguna (username):"
        )

        if user_id is None or not user_id.strip():
            return

        user_id = user_id.strip()

        if self.cari_pengguna(user_id) is None:
            return messagebox.showerror(
                "Kesalahan",
                "Akun pengguna tidak ditemukan. "
                "Siswa harus melakukan registrasi terlebih dahulu."
            )

        indeks, data_lama = self.cari_siswa(user_id)

        if data_lama is not None:
            return messagebox.showerror(
                "Kesalahan",
                "Data siswa sudah tersedia. Gunakan fitur edit."
            )

        ipk = simpledialog.askstring(
            "Tambah Siswa",
            "Masukkan IPK:"
        )

        if ipk is None:
            return

        penghasilan = simpledialog.askstring(
            "Tambah Siswa",
            "Masukkan Penghasilan:"
        )

        if penghasilan is None:
            return

        hasil_validasi = self.validasi_data_siswa(ipk, penghasilan)

        if hasil_validasi is None:
            return

        ipk, penghasilan = hasil_validasi

        data_siswa = [
            user_id,
            str(ipk),
            str(penghasilan)
        ]

        if self.tulis_ke_file(self.FILE_SISWA, data_siswa):
            messagebox.showinfo(
                "Sukses",
                "Data siswa berhasil ditambahkan."
            )

    def masukkan_data_siswa(self, user_id):
        ipk = simpledialog.askstring(
            "Masukkan Data",
            "Masukkan IPK:"
        )

        if ipk is None:
            return

        penghasilan = simpledialog.askstring(
            "Masukkan Data",
            "Masukkan Penghasilan:"
        )

        if penghasilan is None:
            return

        hasil_validasi = self.validasi_data_siswa(ipk, penghasilan)

        if hasil_validasi is None:
            return

        ipk, penghasilan = hasil_validasi

        data_siswa = self.baca_dari_file(self.FILE_SISWA)

        indeks, data_lama = self.cari_siswa(user_id)

        data_baru = [
            user_id,
            str(ipk),
            str(penghasilan)
        ]

        if data_lama is not None:
            data_siswa[indeks] = data_baru

            berhasil = self.simpan_semua_data(
                self.FILE_SISWA,
                data_siswa
            )

            pesan = "Data siswa berhasil diperbarui."

        else:
            berhasil = self.tulis_ke_file(
                self.FILE_SISWA,
                data_baru
            )

            pesan = "Data siswa berhasil disimpan."

        if berhasil:
            messagebox.showinfo("Sukses", pesan)

    def edit_siswa(self):
        user_id = simpledialog.askstring(
            "Edit Siswa",
            "Masukkan ID Pengguna:"
        )

        if user_id is None or not user_id.strip():
            return

        user_id = user_id.strip()

        siswa = self.baca_dari_file(self.FILE_SISWA)
        indeks, data_lama = self.cari_siswa(user_id)

        if data_lama is None:
            return messagebox.showerror(
                "Kesalahan",
                "Data siswa tidak ditemukan."
            )

        ipk = simpledialog.askstring(
            "Edit Siswa",
            "Masukkan IPK baru:",
            initialvalue=data_lama[1]
        )

        if ipk is None:
            return

        penghasilan = simpledialog.askstring(
            "Edit Siswa",
            "Masukkan penghasilan baru:",
            initialvalue=data_lama[2]
        )

        if penghasilan is None:
            return

        hasil_validasi = self.validasi_data_siswa(ipk, penghasilan)

        if hasil_validasi is None:
            return

        ipk, penghasilan = hasil_validasi

        siswa[indeks] = [
            data_lama[0],
            str(ipk),
            str(penghasilan)
        ]

        if self.simpan_semua_data(self.FILE_SISWA, siswa):
            messagebox.showinfo(
                "Sukses",
                "Data siswa berhasil diperbarui."
            )

    def hapus_siswa(self):
        user_id = simpledialog.askstring(
            "Hapus Siswa",
            "Masukkan ID Pengguna:"
        )

        if user_id is None or not user_id.strip():
            return

        user_id = user_id.strip()

        siswa = self.baca_dari_file(self.FILE_SISWA)
        indeks, data_lama = self.cari_siswa(user_id)

        if data_lama is None:
            return messagebox.showerror(
                "Kesalahan",
                "Data siswa tidak ditemukan."
            )

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            f"Apakah Anda yakin ingin menghapus data siswa {user_id}?"
        )

        if not konfirmasi:
            return

        siswa.pop(indeks)

        if self.simpan_semua_data(self.FILE_SISWA, siswa):
            messagebox.showinfo(
                "Sukses",
                "Data siswa berhasil dihapus."
            )

    def menu_utama(self):
        root = tk.Tk()
        root.title("Aplikasi Beasiswa")
        root.geometry("350x300")
        root.resizable(False, False)

        tk.Label(
            root,
            text="APLIKASI BEASISWA",
            font=("Arial", 16, "bold")
        ).pack(pady=20)

        tk.Label(
            root,
            text="Silakan pilih menu:",
            font=("Arial", 10)
        ).pack(pady=5)

        tk.Button(
            root,
            text="Registrasi",
            command=self.registrasi
        ).pack(fill=tk.X, padx=40, pady=5)

        tk.Button(
            root,
            text="Login",
            command=self.login
        ).pack(fill=tk.X, padx=40, pady=5)

        tk.Button(
            root,
            text="Lupa Password",
            command=self.lupa_password
        ).pack(fill=tk.X, padx=40, pady=5)

        tk.Button(
            root,
            text="Keluar",
            command=root.destroy
        ).pack(fill=tk.X, padx=40, pady=5)

        root.mainloop()


if __name__ == "__main__":
    aplikasi = AplikasiBeasiswa()
    aplikasi.menu_utama()
