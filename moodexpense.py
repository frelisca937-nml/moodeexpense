# moodexpense.py
# Aplikasi: MoodExpense - Pencatatan Pengeluaran Berdasarkan Mood
# Fitur utama: add/edit/delete, filter tanggal, filter mood, grafik pie per mood, simpan JSON, notifikasi batas harian
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json, os
from datetime import datetime
import matplotlib
# gunakan backend TkAgg (tkinter)
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

DATA_FILE = "data_pengeluaran.json"

# ---------------- Model ----------------
class Pengeluaran:
    def __init__(self, tanggal, keterangan, kategori, mood, jumlah):
        # tanggal: string format dd-mm-YYYY
        self.tanggal = tanggal
        self.keterangan = keterangan
        self.kategori = kategori
        self.mood = mood
        self.jumlah = float(jumlah)

    def to_dict(self):
        return {
            "tanggal": self.tanggal,
            "keterangan": self.keterangan,
            "kategori": self.kategori,
            "mood": self.mood,
            "jumlah": self.jumlah
        }

# ---------------- Controller ----------------
class PengelolaData:
    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    def tambah(self, pengeluaran: Pengeluaran):
        self.data.append(pengeluaran.to_dict())
        self.save()

    def hapus(self, index):
        del self.data[index]
        self.save()

    def edit(self, index, pengeluaran: Pengeluaran):
        self.data[index] = pengeluaran.to_dict()
        self.save()

    def semua(self):
        return list(self.data)

    def cari_keyword(self, keyword):
        return [p for p in self.data if keyword.lower() in p["keterangan"].lower()]

    def filter_tanggal(self, tanggal_str):
        return [p for p in self.data if p["tanggal"] == tanggal_str]

    def total(self, daftar=None):
        if daftar is None: daftar = self.data
        return sum(p["jumlah"] for p in daftar)

    def total_per_mood(self):
        hasil = {}
        for p in self.data:
            m = p.get("mood", "Tanpa Mood")
            hasil[m] = hasil.get(m, 0) + p["jumlah"]
        return hasil

# ---------------- View / GUI ----------------
class MoodExpenseApp:
    def __init__(self, root):
        self.manager = PengelolaData()
        self.root = root
        root.title("🌷 MoodExpense - Pencatatan Pengeluaran berdasarkan Mood")
        root.geometry("950x650")
        root.configure(bg="#FFF6FB")
        root.resizable(True, True)

        # threshold harian (contoh)
        self.batas_harian = 150000

        self._build_ui()
        self._populate_table(self.manager.semua())

    def _build_ui(self):
        header = tk.Label(self.root, text="MoodExpense — Catat Pengeluaran Sesuai Mood 💖",
                          font=("Segoe UI", 16, "bold"), bg="#FFF6FB", fg="#C84B9E")
        header.pack(pady=8)

        # input frame
        frm = tk.Frame(self.root, bg="#FFF6FB")
        frm.pack(padx=10, fill="x")

        tk.Label(frm, text="Tanggal (dd-mm-YYYY):", bg="#FFF6FB").grid(row=0, column=0, sticky="w")
        self.e_tanggal = tk.Entry(frm, width=16); self.e_tanggal.grid(row=0, column=1, padx=4)
        self.e_tanggal.insert(0, datetime.now().strftime("%d-%m-%Y"))

        tk.Label(frm, text="Keterangan:", bg="#FFF6FB").grid(row=1, column=0, sticky="w")
        self.e_ket = tk.Entry(frm, width=40); self.e_ket.grid(row=1, column=1, columnspan=3, sticky="w", padx=4)

        tk.Label(frm, text="Kategori:", bg="#FFF6FB").grid(row=0, column=2, sticky="w")
        self.c_kat = ttk.Combobox(frm, values=["Makanan","Transportasi","Belanja","Hiburan","Lainnya"], width=18)
        self.c_kat.grid(row=0, column=3, padx=4); self.c_kat.current(0)

        tk.Label(frm, text="Mood:", bg="#FFF6FB").grid(row=0, column=4, sticky="w")
        self.c_mood = ttk.Combobox(frm, values=["Senang","Sedih","Lelah","Stres","Excited","Biasa"], width=14)
        self.c_mood.grid(row=0, column=5, padx=4); self.c_mood.current(0)

        tk.Label(frm, text="Jumlah (Rp):", bg="#FFF6FB").grid(row=1, column=4, sticky="w")
        self.e_jml = tk.Entry(frm, width=18); self.e_jml.grid(row=1, column=5, padx=4)

        # buttons
        btn_frm = tk.Frame(self.root, bg="#FFF6FB")
        btn_frm.pack(pady=6)
        tk.Button(btn_frm, text="➕ Tambah", bg="#FFB6D0", command=self._on_add, width=12).grid(row=0, column=0, padx=6)
        tk.Button(btn_frm, text="✏️ Edit Terpilih", bg="#FFD880", command=self._on_edit, width=12).grid(row=0, column=1, padx=6)
        tk.Button(btn_frm, text="🗑️ Hapus Terpilih", bg="#FF9AA2", command=self._on_delete, width=12).grid(row=0, column=2, padx=6)
        tk.Button(btn_frm, text="🔍 Cari (ket)", bg="#A0E7E5", command=self._on_search, width=12).grid(row=0, column=3, padx=6)
        tk.Button(btn_frm, text="📅 Filter Tanggal", bg="#CDB4DB", command=self._on_filter_date, width=12).grid(row=0, column=4, padx=6)
        tk.Button(btn_frm, text="📊 Grafik Mood", bg="#BDE0FE", command=self._show_pie_chart, width=12).grid(row=0, column=5, padx=6)
        tk.Button(btn_frm, text="📈 Bar Per Kategori", bg="#B5E48C", command=self._show_bar_chart, width=12).grid(row=0, column=6, padx=6)
        tk.Button(btn_frm, text="Export CSV", bg="#E1C6FF", command=self._export_csv, width=12).grid(row=0, column=7, padx=6)

        # table
        cols = ("Tanggal","Keterangan","Kategori","Mood","Jumlah")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=150)
        self.tree.pack(padx=10, pady=8, fill="both", expand=True)

        style = ttk.Style(); style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        # total label
        self.lbl_total = tk.Label(self.root, text="Total: Rp 0", font=("Segoe UI", 12, "bold"), bg="#FFF6FB")
        self.lbl_total.pack(pady=6)

        # area grafik tertanam
        self.fig = plt.Figure(figsize=(4.5,3.2), dpi=90)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side="right", anchor="ne", padx=8, pady=6)

    # ---------- actions ----------
    def _populate_table(self, daftar):
        for i in self.tree.get_children(): self.tree.delete(i)
        total = 0
        for p in daftar:
            self.tree.insert("", "end", values=(p["tanggal"], p["keterangan"], p["kategori"], p.get("mood","-"), p["jumlah"]))
            total += p["jumlah"]
        self.lbl_total.config(text=f"Total: Rp {total:,.0f}")
        # update embedded chart small (mood)
        self._draw_small_pie()

    def _on_add(self):
        tanggal = self.e_tanggal.get().strip()
        ket = self.e_ket.get().strip()
        kat = self.c_kat.get().strip()
        mood = self.c_mood.get().strip()
        jml = self.e_jml.get().strip()
        if not (tanggal and ket and jml):
            messagebox.showwarning("Peringatan","Isi semua kolom (tanggal,keterangan,jumlah).")
            return
        try:
            datetime.strptime(tanggal, "%d-%m-%Y")
            float(jml)
        except:
            messagebox.showerror("Format salah","Tanggal harus dd-mm-YYYY dan jumlah angka.")
            return
        p = Pengeluaran(tanggal, ket, kat, mood, jml)
        self.manager.tambah(p)
        self._populate_table(self.manager.semua())
        messagebox.showinfo("Sukses","Data tersimpan.")
        # cek batas harian
        hari_ini = datetime.now().strftime("%d-%m-%Y")
        total_hari = sum(item["jumlah"] for item in self.manager.filter_tanggal(hari_ini))
        if total_hari > self.batas_harian:
            messagebox.showwarning("Peringatan","Pengeluaran hari ini melebihi batas!")

    def _on_delete(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Pilih","Pilih baris yang ingin dihapus.")
            return
        idx = self.tree.index(sel)
        confirm = messagebox.askyesno("Konfirmasi","Hapus data terpilih?")
        if confirm:
            self.manager.hapus(idx)
            self._populate_table(self.manager.semua())

    def _on_edit(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Pilih","Pilih baris yang ingin diedit.")
            return
        idx = self.tree.index(sel)
        # ambil data lama
        old = self.manager.data[idx]
        # minta input baru via dialog sederhana
        new_tanggal = simpledialog.askstring("Edit","Tanggal (dd-mm-YYYY):", initialvalue=old["tanggal"])
        new_ket = simpledialog.askstring("Edit","Keterangan:", initialvalue=old["keterangan"])
        new_kat = simpledialog.askstring("Edit","Kategori:", initialvalue=old["kategori"])
        new_mood = simpledialog.askstring("Edit","Mood:", initialvalue=old.get("mood",""))
        new_jml = simpledialog.askstring("Edit","Jumlah (Rp):", initialvalue=str(old["jumlah"]))
        if not (new_tanggal and new_ket and new_jml):
            messagebox.showwarning("Peringatan","Kolom wajib wajib diisi.")
            return
        try:
            datetime.strptime(new_tanggal, "%d-%m-%Y")
            float(new_jml)
        except:
            messagebox.showerror("Format salah","Periksa format input.")
            return
        p = Pengeluaran(new_tanggal, new_ket, new_kat, new_mood, new_jml)
        self.manager.edit(idx, p)
        self._populate_table(self.manager.semua())
        messagebox.showinfo("Sukses","Data diubah.")

    def _on_search(self):
        key = simpledialog.askstring("Cari","Masukkan keyword keterangan:")
        if key is None: return
        hasil = self.manager.cari_keyword(key)
        self._populate_table(hasil)

    def _on_filter_date(self):
        t = simpledialog.askstring("Filter Tanggal","Masukkan tanggal (dd-mm-YYYY):", initialvalue=datetime.now().strftime("%d-%m-%Y"))
        if not t: return
        try:
            datetime.strptime(t, "%d-%m-%Y")
        except:
            messagebox.showerror("Format salah","Gunakan format dd-mm-YYYY")
            return
        hasil = self.manager.filter_tanggal(t)
        self._populate_table(hasil)

    def _draw_small_pie(self):
        # gambar ring kecil mood distribution
        self.ax.clear()
        data_mood = self.manager.total_per_mood()
        if data_mood:
            labels = list(data_mood.keys())
            sizes = list(data_mood.values())
            colors = ["#FFB6C1","#FF69B4","#FFD700","#98FB98","#87CEFA","#CDB4DB"][:len(labels)]
            self.ax.pie(sizes, labels=labels, autopct="%1.0f%%", colors=colors)
        else:
            self.ax.text(0.5,0.5,"Belum ada data", ha="center")
        self.canvas.draw()

    def _show_pie_chart(self):
        data_mood = self.manager.total_per_mood()
        if not data_mood:
            messagebox.showinfo("Info","Belum ada data untuk grafik.")
            return
        labels = list(data_mood.keys()); sizes=list(data_mood.values())
        colors = ["#FFB6C1","#FF69B4","#FFD700","#98FB98","#87CEFA","#CDB4DB"][:len(labels)]
        fig, ax = plt.subplots(figsize=(6,6))
        ax.pie(sizes, labels=labels, autopct="%1.1f%%", colors=colors)
        ax.set_title("Distribusi Pengeluaran per Mood")
        plt.show()

    def _show_bar_chart(self):
        # total per kategori
        hasil = {}
        for p in self.manager.data:
            k = p.get("kategori","Lainnya")
            hasil[k] = hasil.get(k,0) + p["jumlah"]
        if not hasil:
            messagebox.showinfo("Info","Belum ada data untuk grafik.")
            return
        cats = list(hasil.keys()); vals = list(hasil.values())
        fig, ax = plt.subplots(figsize=(7,4))
        bars = ax.bar(cats, vals, color=["#FFB6C1","#FF69B4","#FFD700","#98FB98","#87CEFA"])
        ax.set_ylabel("Jumlah (Rp)"); ax.set_title("Total Pengeluaran per Kategori")
        for b in bars:
            ax.annotate(f"Rp{int(b.get_height()):,}", (b.get_x()+b.get_width()/2, b.get_height()), ha="center", va="bottom")
        plt.show()

    def _export_csv(self):
        fname = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV file","*.csv")])
        if not fname: return
        try:
            import csv
            with open(fname, "w", newline='', encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["tanggal","keterangan","kategori","mood","jumlah"])
                for p in self.manager.data:
                    w.writerow([p["tanggal"], p["keterangan"], p.get("kategori",""), p.get("mood",""), p["jumlah"]])
            messagebox.showinfo("Sukses","Data diekspor ke CSV.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

# ------------- run --------------
if __name__ == "__main__":
    root = tk.Tk()
    app = MoodExpenseApp(root)
    root.mainloop()

