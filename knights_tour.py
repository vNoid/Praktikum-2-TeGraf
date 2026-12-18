import random
import tkinter as tk

N = 8
LANGKAH_KUDA = [
    (1, 2), (2, 1), (2, -1), (1, -2),
    (-1, -2), (-2, -1), (-2, 1), (-1, 2)
]

def cari_tetangga(kotak):
    baris, kolom = kotak

    return [
        (baris + db, kolom + dk)
        for db, dk in LANGKAH_KUDA
        if 0 <= baris + db < N and 0 <= kolom + dk < N
    ]

def bisa_melangkah(a, b):
    return b in cari_tetangga(a)

def cari_rute(awal, tour_tertutup):
    batas_percobaan = 100

    for _ in range(batas_percobaan):
        rute = [awal]
        dikunjungi = {awal}
        sisa_langkah = [5000]

        def backtracking():
            sisa_langkah[0] -= 1

            if sisa_langkah[0] < 0:
                return False

            if len(rute) == N * N:
                return (
                    bisa_melangkah(rute[-1], awal)
                    == tour_tertutup
                )

            calon = [
                kotak for kotak in cari_tetangga(rute[-1])
                if kotak not in dikunjungi
            ]

            random.shuffle(calon)

            calon.sort(
                key=lambda kotak: sum(
                    x not in dikunjungi
                    for x in cari_tetangga(kotak)
                )
            )

            for kotak in calon:
                rute.append(kotak)
                dikunjungi.add(kotak)

                if backtracking():
                    return True

                rute.pop()
                dikunjungi.remove(kotak)

            return False

        if backtracking():
            return rute

    return None

UKURAN = 70
MARGIN = 30

awal, rute, indeks, job = (0, 0), [], 0, None

def posisi_tengah(kotak):
    baris, kolom = kotak

    return (
        MARGIN + kolom * UKURAN + UKURAN / 2,
        MARGIN + baris * UKURAN + UKURAN / 2
    )

def gambar_papan():
    canvas.delete("all")

    tampil = rute[:indeks]

    for baris in range(N):
        for kolom in range(N):
            warna = (
                "#f7d9ae" if (baris + kolom) % 2 == 0
                else "#c98b4b"
            )

            if (baris, kolom) == awal:
                warna = "#8fd18f"

            canvas.create_rectangle(
                MARGIN + kolom * UKURAN,
                MARGIN + baris * UKURAN,
                MARGIN + (kolom + 1) * UKURAN,
                MARGIN + (baris + 1) * UKURAN,
                fill=warna
            )

    for i in range(N):
        canvas.create_text(
            MARGIN + i * UKURAN + UKURAN / 2,
            MARGIN + N * UKURAN + 15,
            text="abcdefgh"[i]
        )

        canvas.create_text(
            15,
            MARGIN + i * UKURAN + UKURAN / 2,
            text=str(N - i)
        )

    for a, b in zip(tampil, tampil[1:]):
        canvas.create_line(
            *posisi_tengah(a),
            *posisi_tengah(b),
            width=2,
            fill="#222"
        )

    selesai = bool(rute) and indeks == len(rute)

    if selesai and tour_tertutup.get():
        canvas.create_line(
            *posisi_tengah(rute[-1]),
            *posisi_tengah(awal),
            width=2,
            fill="red",
            dash=(6, 3)
        )

    if tampilkan_nomor.get():
        for i, kotak in enumerate(tampil, 1):
            x, y = posisi_tengah(kotak)

            canvas.create_oval(
                x - 13, y - 13,
                x + 13, y + 13,
                fill="white",
                outline="#222"
            )

            canvas.create_text(
                x, y,
                text=str(i),
                font=("Arial", 9, "bold")
            )

    if not tampil:
        canvas.create_text(
            *posisi_tengah(awal),
            text="♞",
            font=("Arial", 36)
        )

    elif not selesai:
        x, y = posisi_tengah(tampil[-1])

        canvas.create_text(
            x, y,
            text="♞",
            font=("Arial", 36),
            fill="red"
        )

def hentikan_animasi():
    global job

    if job is not None:
        root.after_cancel(job)
        job = None

def animasikan():
    global indeks, job

    job = None

    if indeks < len(rute):
        indeks += 1
        gambar_papan()

        info.set(f"Langkah {indeks} dari {N * N}")

        job = root.after(
            kecepatan.get(),
            animasikan
        )

    else:
        info.set(
            "Selesai! " +
            (
                "Closed Tour: kuda dapat kembali ke kotak awal."
                if tour_tertutup.get()
                else "Open Tour: seluruh kotak berhasil dikunjungi."
            )
        )

def mulai():
    global rute, indeks

    hentikan_animasi()

    info.set("Sedang mencari rute...")
    root.update_idletasks()

    rute = cari_rute(awal, tour_tertutup.get())
    indeks = 0

    if rute is None:
        gambar_papan()
        info.set(
            "Rute belum ditemukan. Silakan coba kembali."
        )
        return

    animasikan()

def tampilkan_langsung():
    global rute, indeks

    hentikan_animasi()

    if not rute:
        info.set("Silakan cari rute terlebih dahulu.")
        return

    indeks = len(rute)
    gambar_papan()

    info.set(
        "Selesai! " +
        (
            "Closed Tour: kuda dapat kembali ke kotak awal."
            if tour_tertutup.get()
            else "Open Tour: seluruh kotak berhasil dikunjungi."
        )
    )


def reset():
    global rute, indeks

    hentikan_animasi()

    rute = []
    indeks = 0

    gambar_papan()

    info.set(
        f"Kotak awal: {'abcdefgh'[awal[1]]}{N - awal[0]} "
        "(klik papan untuk mengganti)"
    )

def pilih_kotak(event):
    global awal

    baris = (event.y - MARGIN) // UKURAN
    kolom = (event.x - MARGIN) // UKURAN

    if 0 <= baris < N and 0 <= kolom < N:
        awal = (baris, kolom)
        reset()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("The Knight's Tour")

    panel = tk.Frame(root, padx=15, pady=20)
    panel.pack(side="right", fill="y")

    canvas = tk.Canvas(
        root,
        width=N * UKURAN + 2 * MARGIN,
        height=N * UKURAN + 2 * MARGIN
    )
    canvas.pack(side="left")

    canvas.bind("<Button-1>", pilih_kotak)

    tour_tertutup = tk.BooleanVar(value=False)
    tampilkan_nomor = tk.BooleanVar(value=True)
    info = tk.StringVar()

    tk.Label(
        panel,
        text="Jenis Tour",
        font=("Arial", 11, "bold")
    ).pack(anchor="w")

    tk.Radiobutton(
        panel,
        text="Open Tour",
        variable=tour_tertutup,
        value=False,
        command=reset
    ).pack(anchor="w")

    tk.Radiobutton(
        panel,
        text="Closed Tour",
        variable=tour_tertutup,
        value=True,
        command=reset
    ).pack(anchor="w")

    tk.Checkbutton(
        panel,
        text="Tampilkan nomor langkah",
        variable=tampilkan_nomor,
        command=gambar_papan
    ).pack(anchor="w", pady=15)

    tk.Label(
        panel,
        text="Jeda animasi (ms)"
    ).pack(anchor="w")

    kecepatan = tk.Scale(
        panel,
        from_=20,
        to=800,
        orient="horizontal",
        length=180
    )
    kecepatan.set(200)
    kecepatan.pack(anchor="w")

    tombol = [
        ("Mulai animasi", mulai),
        ("Tampilkan langsung", tampilkan_langsung),
        ("Reset", reset)
    ]

    for teks, aksi in tombol:
        tk.Button(
            panel,
            text=teks,
            width=20,
            command=aksi
        ).pack(pady=5)

    tk.Label(
        panel,
        textvariable=info,
        wraplength=200,
        justify="left"
    ).pack(anchor="w", pady=15)

    reset()
    root.mainloop()