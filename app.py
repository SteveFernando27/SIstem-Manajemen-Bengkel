from flask import Flask, render_template, request, redirect, url_for, abort, flash
import pyodbc

app = Flask(__name__)

app.secret_key = "bengkel_motor_dev_2026"

from datetime import datetime

from decimal import Decimal, InvalidOperation

# Konfigurasi koneksi SQL Server
def get_db_connection():
    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=LAPTOP-IL061I19;"
        "DATABASE=DB_BengkelMotor;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    connection = pyodbc.connect(connection_string)
    return connection


@app.route("/")
def index():
    return render_template("index.html")

# route pelanggan
@app.route("/pelanggan")
def halaman_pelanggan():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id_pelanggan,
            nama_pelanggan,
            no_telp,
            alamat,
            email
        FROM pelanggan
        ORDER BY id_pelanggan
    """)

    data_pelanggan = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "pelanggan.html",
        pelanggan=data_pelanggan
    )

# menambahkan pelanggan
@app.route("/pelanggan/tambah", methods=["GET", "POST"])
def tambah_pelanggan():

    if request.method == "POST":

        nama = request.form["nama_pelanggan"]
        no_telp = request.form["no_telp"]
        alamat = request.form["alamat"]
        email = request.form["email"]

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO pelanggan
            (nama_pelanggan, no_telp, alamat, email)
            VALUES (?, ?, ?, ?)
        """, (nama, no_telp, alamat, email))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("halaman_pelanggan"))

    return render_template("tambah_pelanggan.html")

# mengubah data pelanggan
@app.route("/pelanggan/edit/<int:id_pelanggan>", methods=["GET", "POST"])
def edit_pelanggan(id_pelanggan):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        nama = request.form["nama_pelanggan"]
        no_telp = request.form["no_telp"]
        alamat = request.form["alamat"]
        email = request.form["email"]

        cursor.execute("""
            UPDATE pelanggan
            SET nama_pelanggan = ?,
                no_telp = ?,
                alamat = ?,
                email = ?
            WHERE id_pelanggan = ?
        """, (nama, no_telp, alamat, email, id_pelanggan))

        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for("halaman_pelanggan"))

    cursor.execute("""
        SELECT id_pelanggan, nama_pelanggan, no_telp, alamat, email
        FROM pelanggan
        WHERE id_pelanggan = ?
    """, (id_pelanggan,))

    pelanggan = cursor.fetchone()

    cursor.close()
    connection.close()

    if pelanggan is None:
        abort(404)

    return render_template(
        "edit_pelanggan.html",
        pelanggan=pelanggan
    )

# buat menghapus pelanggan
@app.route("/pelanggan/hapus/<int:id_pelanggan>", methods=["POST"])
def hapus_pelanggan(id_pelanggan):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            DELETE FROM pelanggan
            WHERE id_pelanggan = ?
        """, (id_pelanggan,))

        if cursor.rowcount == 0:
            abort(404)

        connection.commit()
        flash("Data pelanggan berhasil dihapus!", "success")

    except pyodbc.IntegrityError:
        connection.rollback()
        flash(
            "Pelanggan tidak bisa dihapus karena masih memiliki data kendaraan.",
            "error"
        )

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("halaman_pelanggan"))

# 
@app.route("/kendaraan")
def halaman_kendaraan():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            k.id_kendaraan,
            p.nama_pelanggan,
            k.no_polisi,
            k.merk,
            k.model,
            k.tahun,
            k.warna,
            k.status_aktif
        FROM kendaraan AS k
        INNER JOIN pelanggan AS p
            ON k.id_pelanggan = p.id_pelanggan
        ORDER BY k.id_kendaraan
    """)

    data_kendaraan = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "kendaraan.html",
        kendaraan=data_kendaraan
    )

# untuk menambahkan kendaraan
@app.route("/kendaraan/tambah", methods=["GET", "POST"])
def tambah_kendaraan():

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        id_pelanggan = request.form["id_pelanggan"]
        no_polisi = request.form["no_polisi"]
        merk = request.form["merk"]
        model = request.form["model"]
        tahun = request.form["tahun"]
        warna = request.form["warna"]

        cursor.execute("""
            INSERT INTO kendaraan
            (id_pelanggan, no_polisi, merk, model, tahun, warna)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (id_pelanggan, no_polisi, merk, model, tahun, warna))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Data kendaraan berhasil ditambahkan!", "success")

        return redirect(url_for("halaman_kendaraan"))

    cursor.execute("""
        SELECT id_pelanggan, nama_pelanggan
        FROM pelanggan
        ORDER BY nama_pelanggan
    """)

    data_pelanggan = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "tambah_kendaraan.html",
        pelanggan=data_pelanggan
    )

# untuk edit data kendaraan
@app.route("/kendaraan/edit/<int:id_kendaraan>", methods=["GET", "POST"])
def edit_kendaraan(id_kendaraan):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        id_pelanggan = request.form["id_pelanggan"]
        no_polisi = request.form["no_polisi"]
        merk = request.form["merk"]
        model = request.form["model"]
        tahun = request.form["tahun"]
        warna = request.form["warna"]

        cursor.execute("""
            UPDATE kendaraan
            SET id_pelanggan = ?,
                no_polisi = ?,
                merk = ?,
                model = ?,
                tahun = ?,
                warna = ?
            WHERE id_kendaraan = ?
        """, (
            id_pelanggan,
            no_polisi,
            merk,
            model,
            tahun,
            warna,
            id_kendaraan
        ))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Data kendaraan berhasil diperbarui!", "success")

        return redirect(url_for("halaman_kendaraan"))

    cursor.execute("""
        SELECT id_kendaraan, id_pelanggan, no_polisi,
               merk, model, tahun, warna
        FROM kendaraan
        WHERE id_kendaraan = ?
    """, (id_kendaraan,))

    kendaraan = cursor.fetchone()

    if kendaraan is None:
        cursor.close()
        connection.close()
        abort(404)

    cursor.execute("""
        SELECT id_pelanggan, nama_pelanggan
        FROM pelanggan
        ORDER BY nama_pelanggan
    """)

    data_pelanggan = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "edit_kendaraan.html",
        kendaraan=kendaraan,
        pelanggan=data_pelanggan
    )

# untuk mengnonaktivkan kendaraan(kalo kendaraannya dijual sama pemilik)
@app.route("/kendaraan/nonaktifkan/<int:id_kendaraan>", methods=["POST"])
def nonaktifkan_kendaraan(id_kendaraan):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE kendaraan
        SET status_aktif = 0
        WHERE id_kendaraan = ?
    """, (id_kendaraan,))

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        abort(404)

    connection.commit()

    cursor.close()
    connection.close()

    flash("Kendaraan berhasil dinonaktifkan!", "success")

    return redirect(url_for("halaman_kendaraan"))

# mengaktivkan kembali kendaraan
@app.route("/kendaraan/aktifkan/<int:id_kendaraan>", methods=["POST"])
def aktifkan_kendaraan(id_kendaraan):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE kendaraan
        SET status_aktif = 1
        WHERE id_kendaraan = ?
    """, (id_kendaraan,))

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        abort(404)

    connection.commit()

    cursor.close()
    connection.close()

    flash("Kendaraan berhasil diaktifkan kembali!", "success")

    return redirect(url_for("halaman_kendaraan"))

# route untuk mekanik
@app.route("/mekanik")
def halaman_mekanik():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id_mekanik,
            nama_mekanik,
            no_telp,
            alamat,
            spesialisasi,
            status_aktif
        FROM mekanik
        ORDER BY id_mekanik
    """)

    data_mekanik = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "mekanik.html",
        mekanik=data_mekanik
    )

# menambahkan mekanikb
@app.route("/mekanik/tambah", methods=["GET", "POST"])
def tambah_mekanik():

    if request.method == "POST":

        nama_mekanik = request.form["nama_mekanik"]
        no_telp = request.form["no_telp"]
        alamat = request.form["alamat"]
        spesialisasi = request.form["spesialisasi"]

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO mekanik
            (nama_mekanik, no_telp, alamat, spesialisasi)
            VALUES (?, ?, ?, ?)
        """, (
            nama_mekanik,
            no_telp,
            alamat,
            spesialisasi
        ))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Data mekanik berhasil ditambahkan!", "success")

        return redirect(url_for("halaman_mekanik"))

    return render_template("tambah_mekanik.html")

# mengubah informasi mekanik
@app.route("/mekanik/edit/<int:id_mekanik>", methods=["GET", "POST"])
def edit_mekanik(id_mekanik):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == "POST":

        nama_mekanik = request.form["nama_mekanik"]
        no_telp = request.form["no_telp"]
        alamat = request.form["alamat"]
        spesialisasi = request.form["spesialisasi"]

        cursor.execute("""
            UPDATE mekanik
            SET nama_mekanik = ?,
                no_telp = ?,
                alamat = ?,
                spesialisasi = ?
            WHERE id_mekanik = ?
        """, (
            nama_mekanik,
            no_telp,
            alamat,
            spesialisasi,
            id_mekanik
        ))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Data mekanik berhasil diperbarui!", "success")

        return redirect(url_for("halaman_mekanik"))

    cursor.execute("""
        SELECT id_mekanik, nama_mekanik,
               no_telp, alamat, spesialisasi
        FROM mekanik
        WHERE id_mekanik = ?
    """, (id_mekanik,))

    mekanik = cursor.fetchone()

    cursor.close()
    connection.close()

    if mekanik is None:
        abort(404)

    return render_template(
        "edit_mekanik.html",
        mekanik=mekanik
    )

# menonaktivkan mekanik
@app.route("/mekanik/nonaktifkan/<int:id_mekanik>", methods=["POST"])
def nonaktifkan_mekanik(id_mekanik):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE mekanik
        SET status_aktif = 0
        WHERE id_mekanik = ?
    """, (id_mekanik,))

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        abort(404)

    connection.commit()

    cursor.close()
    connection.close()

    flash("Mekanik berhasil dinonaktifkan!", "success")

    return redirect(url_for("halaman_mekanik"))

# mengaktivkan mekanik kembali
@app.route("/mekanik/aktifkan/<int:id_mekanik>", methods=["POST"])
def aktifkan_mekanik(id_mekanik):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE mekanik
        SET status_aktif = 1
        WHERE id_mekanik = ?
    """, (id_mekanik,))

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        abort(404)

    connection.commit()

    cursor.close()
    connection.close()

    flash("Mekanik berhasil diaktifkan kembali!", "success")

    return redirect(url_for("halaman_mekanik"))

# LAYANAN
@app.route('/layanan')
def layanan():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id_layanan, nama_layanan, deskripsi,
               harga, estimasi_menit, status_aktif
        FROM layanan
    """)

    layanan = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('layanan.html', layanan=layanan)

# menambahkan layanan
@app.route("/layanan/tambah", methods=["GET", "POST"])
def tambah_layanan():

    if request.method == "POST":

        nama_layanan = request.form["nama_layanan"]
        deskripsi = request.form["deskripsi"]
        harga = request.form["harga"]
        estimasi_menit = request.form["estimasi_menit"]

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO layanan
            (nama_layanan, deskripsi, harga, estimasi_menit)
            VALUES (?, ?, ?, ?)
        """, (
            nama_layanan,
            deskripsi,
            harga,
            estimasi_menit
        ))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Layanan berhasil ditambahkan!", "success")

        return redirect(url_for("layanan"))

    return render_template("tambah_layanan.html")

# edit layanan
@app.route('/layanan/edit/<int:id_layanan>', methods=['GET', 'POST'])
def edit_layanan(id_layanan):
    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == 'POST':
        nama_layanan = request.form['nama_layanan']
        deskripsi = request.form['deskripsi']
        harga = request.form['harga']
        estimasi_menit = request.form['estimasi_menit']

        cursor.execute("""
            UPDATE layanan
            SET nama_layanan = ?,
                deskripsi = ?,
                harga = ?,
                estimasi_menit = ?
            WHERE id_layanan = ?
        """, (nama_layanan, deskripsi, harga,
              estimasi_menit, id_layanan))

        connection.commit()
        cursor.close()
        connection.close()

        flash('Data layanan berhasil diperbarui!', 'success')
        return redirect(url_for('layanan'))

    cursor.execute("""
        SELECT id_layanan, nama_layanan, deskripsi,
               harga, estimasi_menit
        FROM layanan
        WHERE id_layanan = ?
    """, (id_layanan,))

    layanan = cursor.fetchone()

    cursor.close()
    connection.close()

    if layanan is None:
        abort(404)

    return render_template('edit_layanan.html', layanan=layanan)

# menonaktivkan layanan
@app.route('/layanan/nonaktifkan/<int:id_layanan>', methods=['POST'])
def nonaktifkan_layanan(id_layanan):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE layanan
        SET status_aktif = 0
        WHERE id_layanan = ?
    """, (id_layanan,))

    connection.commit()
    cursor.close()
    connection.close()

    flash('Layanan berhasil dinonaktifkan!', 'success')

    return redirect(url_for('layanan'))

# mengaktivkan layanan
@app.route('/layanan/aktifkan/<int:id_layanan>', methods=['POST'])
def aktifkan_layanan(id_layanan):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE layanan
        SET status_aktif = 1
        WHERE id_layanan = ?
    """, (id_layanan,))

    connection.commit()
    cursor.close()
    connection.close()

    flash('Layanan berhasil diaktifkan kembali!', 'success')

    return redirect(url_for('layanan'))

# SPAREPART
@app.route('/sparepart')
def sparepart():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id_sparepart,
            nama_sparepart,
            merk,
            stok,
            harga,
            satuan,
            status_aktif
        FROM sparepart
    """)

    sparepart = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'sparepart.html',
        sparepart=sparepart
    )

# route untuk tambah sparepart
@app.route('/sparepart/tambah', methods=['GET', 'POST'])
def tambah_sparepart():

    if request.method == 'POST':

        nama_sparepart = request.form['nama_sparepart']
        merk = request.form['merk']
        stok = request.form['stok']
        harga = request.form['harga']
        satuan = request.form['satuan']

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO sparepart
            (nama_sparepart, merk, stok, harga, satuan)
            VALUES (?, ?, ?, ?, ?)
        """, (
            nama_sparepart,
            merk,
            stok,
            harga,
            satuan
        ))

        connection.commit()

        cursor.close()
        connection.close()

        flash('Sparepart berhasil ditambahkan!', 'success')

        return redirect(url_for('sparepart'))

    return render_template('tambah_sparepart.html')

# route untuk mengedit sparepart
@app.route('/sparepart/edit/<int:id_sparepart>', methods=['GET', 'POST'])
def edit_sparepart(id_sparepart):

    connection = get_db_connection()
    cursor = connection.cursor()

    if request.method == 'POST':

        nama_sparepart = request.form['nama_sparepart']
        merk = request.form['merk']
        harga = request.form['harga']
        satuan = request.form['satuan']

        cursor.execute("""
            UPDATE sparepart
            SET nama_sparepart = ?,
                merk = ?,
                harga = ?,
                satuan = ?
            WHERE id_sparepart = ?
        """, (
            nama_sparepart,
            merk,
            harga,
            satuan,
            id_sparepart
        ))

        connection.commit()
        cursor.close()
        connection.close()

        flash('Data sparepart berhasil diperbarui!', 'success')

        return redirect(url_for('sparepart'))

    cursor.execute("""
        SELECT id_sparepart, nama_sparepart,
               merk, harga, satuan
        FROM sparepart
        WHERE id_sparepart = ?
    """, (id_sparepart,))

    sparepart = cursor.fetchone()

    cursor.close()
    connection.close()

    if sparepart is None:
        abort(404)

    return render_template(
        'edit_sparepart.html',
        sparepart=sparepart
    )

@app.route('/sparepart/nonaktifkan/<int:id_sparepart>', methods=['POST'])
def nonaktifkan_sparepart(id_sparepart):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE sparepart
        SET status_aktif = 0
        WHERE id_sparepart = ?
    """, (id_sparepart,))

    connection.commit()
    cursor.close()
    connection.close()

    flash('Sparepart berhasil dinonaktifkan!', 'success')

    return redirect(url_for('sparepart'))

# mengaktifkan sparepart(kalo di bengkel biasanya dipakai jika sparepart sudah tidak lagi diproduksi atau saat bengkel berganti pemasok atau merk)
@app.route('/sparepart/aktifkan/<int:id_sparepart>', methods=['POST'])
def aktifkan_sparepart(id_sparepart):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE sparepart
        SET status_aktif = 1
        WHERE id_sparepart = ?
    """, (id_sparepart,))

    connection.commit()
    cursor.close()
    connection.close()

    flash('Sparepart berhasil diaktifkan kembali!', 'success')

    return redirect(url_for('sparepart'))


@app.route('/stok_masuk')
def halaman_stok_masuk():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id_sparepart, nama_sparepart, merk
        FROM sparepart
        WHERE status_aktif = 1
        ORDER BY nama_sparepart
    """)

    sparepart = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "stok_masuk.html",
        sparepart=sparepart
    )



# route untuk stok masuk

@app.route('/stok_masuk/tambah', methods=['POST'])
def tambah_stok_masuk():

    id_sparepart = request.form['id_sparepart']
    tanggal_masuk = request.form['tanggal_masuk']
    jumlah = int(request.form['jumlah'])
    harga_beli = float(request.form['harga_beli'])
    keterangan = request.form['keterangan']

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        if jumlah <= 0:
            raise Exception("Jumlah harus lebih dari 0!")

        # Cek apakah sparepart tersedia
        cursor.execute("""
            SELECT id_sparepart
            FROM dbo.sparepart
            WHERE id_sparepart = ?
        """, (id_sparepart,))

        if cursor.fetchone() is None:
            raise Exception("Sparepart tidak ditemukan!")

        # Catat barang masuk
        cursor.execute("""
            INSERT INTO dbo.stok_masuk
            (id_sparepart, tanggal_masuk, jumlah,
             harga_beli, keterangan)
            VALUES (?, ?, ?, ?, ?)
        """, (id_sparepart, tanggal_masuk, jumlah,
              harga_beli, keterangan))

        # Tambahkan stok sparepart
        cursor.execute("""
            UPDATE dbo.sparepart
            SET stok = stok + ?
            WHERE id_sparepart = ?
        """, (jumlah, id_sparepart))

        conn.commit()

        flash("Barang masuk berhasil dicatat!", "success")
        return redirect(url_for('index'))

    except Exception as e:
        conn.rollback()
        print("ERROR:", e)
        return f"Terjadi kesalahan: {e}"

    finally:
        cursor.close()
        conn.close()

# SERVIS
@app.route('/servis/tambah')
def tambah_servis():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Mengambil kendaraan yang aktif
    cursor.execute("""
        SELECT
            id_kendaraan,
            no_polisi,
            merk,
            model
        FROM dbo.kendaraan
        WHERE status_aktif = 1
        ORDER BY no_polisi
    """)

    kendaraan = cursor.fetchall()

    # Mengambil mekanik yang aktif
    cursor.execute("""
        SELECT
            id_mekanik,
            nama_mekanik,
            spesialisasi
        FROM dbo.mekanik
        WHERE status_aktif = 1
        ORDER BY nama_mekanik
    """)

    mekanik = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'tambah_servis.html',
        kendaraan=kendaraan,
        mekanik=mekanik
    )

# route untuk menyimpan data servis
@app.route('/servis/tambah/simpan', methods=['POST'])
def simpan_servis():

    tanggal_servis = request.form['tanggal_servis']
    id_kendaraan = request.form['id_kendaraan']
    id_mekanik = request.form['id_mekanik']
    keluhan = request.form['keluhan']

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Membuat tanggal dan nomor servis
        tanggal = datetime.strptime(
            tanggal_servis, '%Y-%m-%d'
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM dbo.servis
        """)

        jumlah_servis = cursor.fetchone()[0] + 1

        no_servis = f"SRV{jumlah_servis:03d}"

        # Menyimpan transaksi servis
        cursor.execute("""
            INSERT INTO dbo.servis
            (
                id_kendaraan,
                id_mekanik,
                no_servis,
                tanggal_servis,
                keluhan,
                status_servis
            )
            OUTPUT INSERTED.id_servis
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            id_kendaraan,
            id_mekanik,
            no_servis,
            tanggal,
            keluhan,
            'Menunggu'
        ))

        id_servis = cursor.fetchone()[0]

        conn.commit()

        flash(
            f"Transaksi servis {no_servis} berhasil dibuat!",
            "success"
        )

        return redirect(url_for(
            'detail_servis',
            id_servis=id_servis
        ))

    except Exception as e:

        conn.rollback()
        print("ERROR TRANSAKSI SERVIS:", e)

        return f"Terjadi kesalahan: {e}"

    finally:

        cursor.close()
        conn.close()

# menambahkan layanan transaksi
@app.route('/servis/<int:id_servis>/detail')
def detail_servis(id_servis):

    conn = get_db_connection()
    cursor = conn.cursor()

    # Mengambil informasi transaksi servis
    cursor.execute("""
        SELECT
            s.id_servis,
            s.no_servis,
            s.tanggal_servis,
            s.keluhan,
            s.status_servis,
            k.no_polisi,
            k.merk,
            k.model,
            m.nama_mekanik
        FROM dbo.servis s
        JOIN dbo.kendaraan k
            ON s.id_kendaraan = k.id_kendaraan
        JOIN dbo.mekanik m
            ON s.id_mekanik = m.id_mekanik
        WHERE s.id_servis = ?
    """, (id_servis,))

    servis = cursor.fetchone()

    if servis is None:
        cursor.close()
        conn.close()
        abort(404)

    # Mengambil daftar layanan yang tersedia
    cursor.execute("""
        SELECT
            id_layanan,
            nama_layanan,
            harga
        FROM dbo.layanan
        WHERE status_aktif = 1
        ORDER BY nama_layanan
    """)

    layanan = cursor.fetchall()

# Mengambil daftar sparepart aktif
    cursor.execute("""
        SELECT
            id_sparepart,
            nama_sparepart,
            merk,
            stok,
            harga
        FROM dbo.sparepart
        WHERE status_aktif = 1
        ORDER BY nama_sparepart
    """)

    sparepart = cursor.fetchall()

# Mengambil sparepart yang sudah digunakan
    cursor.execute("""
        SELECT
            ds.id_detail_sparepart,
            s.nama_sparepart,
            ds.jumlah,
            ds.harga_saat_pakai
        FROM dbo.detail_sparepart ds
        JOIN dbo.sparepart s
            ON ds.id_sparepart = s.id_sparepart
        WHERE ds.id_servis = ?
    """, (id_servis,))

    detail_sparepart = cursor.fetchall()

    # Mengambil layanan yang sudah dimasukkan
    cursor.execute("""
        SELECT
            ds.id_layanan,
            l.nama_layanan,
            ds.jumlah,
            ds.harga_saat_servis
        FROM dbo.detail_servis ds
        JOIN dbo.layanan l
            ON ds.id_layanan = l.id_layanan
        WHERE ds.id_servis = ?
    """, (id_servis,))

    detail = cursor.fetchall()

    cursor.close()
    conn.close()
    total_layanan = 0
# -----
    for d in detail:
        total_layanan += d[2] * d[3]
    total_sparepart = 0

    for d in detail_sparepart:
        total_sparepart += d[2] * d[3]

    total_biaya = total_layanan + total_sparepart
#
    return render_template(
        'detail_servis.html',
        servis=servis,
        layanan=layanan,
        detail=detail,
        total_layanan=total_layanan,
        sparepart=sparepart,
        detail_sparepart=detail_sparepart,
        total_sparepart=total_sparepart,
        total_biaya=total_biaya
    )

# memasukan layanan ke transaksi
@app.route('/servis/<int:id_servis>/detail/tambah', methods=['POST'])
def tambah_detail_servis(id_servis):

    id_layanan = request.form['id_layanan']
    jumlah = int(request.form['jumlah'])

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Mengambil harga layanan saat ini
        cursor.execute("""
            SELECT harga
            FROM dbo.layanan
            WHERE id_layanan = ?
              AND status_aktif = 1
        """, (id_layanan,))

        layanan = cursor.fetchone()

        if layanan is None:
            abort(404)

        harga = layanan[0]

        # Mengecek apakah layanan sudah ada
        cursor.execute("""
            SELECT jumlah
            FROM dbo.detail_servis
            WHERE id_servis = ?
              AND id_layanan = ?
        """, (id_servis, id_layanan))

        detail = cursor.fetchone()

        if detail is not None:

            # Jika sudah ada, jumlahnya ditambahkan
            jumlah_baru = detail[0] + jumlah

            cursor.execute("""
                UPDATE dbo.detail_servis
                SET jumlah = ?
                WHERE id_servis = ?
                  AND id_layanan = ?
            """, (jumlah_baru, id_servis, id_layanan))

        else:

            # Jika belum ada, buat detail baru
            cursor.execute("""
                INSERT INTO dbo.detail_servis
                (
                    id_servis,
                    id_layanan,
                    jumlah,
                    harga_saat_servis
                )
                VALUES (?, ?, ?, ?)
            """, (
                id_servis,
                id_layanan,
                jumlah,
                harga
            ))

        conn.commit()

        flash("Layanan berhasil ditambahkan!", "success")

        return redirect(url_for(
            'detail_servis',
            id_servis=id_servis
        ))

    except Exception as e:

        conn.rollback()
        print("ERROR TAMBAH DETAIL SERVIS:", e)

        return f"Terjadi kesalahan: {e}"

    finally:

        cursor.close()
        conn.close()

# menghapus transaksi 
@app.route('/servis/<int:id_servis>/detail/hapus/<int:id_layanan>')
def hapus_detail_servis(id_servis, id_layanan):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            DELETE FROM dbo.detail_servis
            WHERE id_servis = ?
              AND id_layanan = ?
        """, (id_servis, id_layanan))

        conn.commit()

        flash("Layanan berhasil dihapus!", "success")

        return redirect(url_for(
            'detail_servis',
            id_servis=id_servis
        ))

    except Exception as e:

        conn.rollback()
        print("ERROR HAPUS DETAIL SERVIS:", e)

        return f"Terjadi kesalahan: {e}"

    finally:

        cursor.close()
        conn.close()

# routee untuk menambahkan sparepart servis
@app.route('/servis/<int:id_servis>/sparepart/tambah',
           methods=['POST'])
def tambah_sparepart_servis(id_servis):

    id_sparepart = request.form['id_sparepart']
    jumlah = int(request.form['jumlah'])

    if jumlah <= 0:
        return "Jumlah sparepart harus lebih dari 0"

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Mengambil informasi sparepart
        cursor.execute("""
            SELECT stok, harga
            FROM dbo.sparepart
            WHERE id_sparepart = ?
              AND status_aktif = 1
        """, (id_sparepart,))

        sparepart = cursor.fetchone()

        if sparepart is None:
            return "Sparepart tidak ditemukan atau tidak aktif"

        harga = sparepart[1]

        # Mengurangi stok secara aman
        cursor.execute("""
            UPDATE dbo.sparepart
            SET stok = stok - ?
            WHERE id_sparepart = ?
              AND stok >= ?
              AND status_aktif = 1
        """, (jumlah, id_sparepart, jumlah))

        if cursor.rowcount == 0:
            conn.rollback()
            return "Stok sparepart tidak mencukupi"

        # Mengecek apakah sparepart sudah digunakan
        cursor.execute("""
            SELECT id_detail_sparepart, jumlah
            FROM dbo.detail_sparepart
            WHERE id_servis = ?
              AND id_sparepart = ?
        """, (id_servis, id_sparepart))

        detail = cursor.fetchone()

        if detail is not None:

            jumlah_baru = detail[1] + jumlah

            cursor.execute("""
                UPDATE dbo.detail_sparepart
                SET jumlah = ?
                WHERE id_detail_sparepart = ?
            """, (jumlah_baru, detail[0]))

        else:

            cursor.execute("""
                INSERT INTO dbo.detail_sparepart
                (
                    id_servis,
                    id_sparepart,
                    jumlah,
                    harga_saat_pakai
                )
                VALUES (?, ?, ?, ?)
            """, (
                id_servis,
                id_sparepart,
                jumlah,
                harga
            ))

        conn.commit()

        flash("Sparepart berhasil ditambahkan!", "success")

        return redirect(url_for(
            'detail_servis',
            id_servis=id_servis
        ))

    except Exception as e:

        conn.rollback()
        print("ERROR TAMBAH SPAREPART:", e)

        return f"Terjadi kesalahan: {e}"

    finally:

        cursor.close()
        conn.close()

# menghapus sparepart
@app.route('/servis/<int:id_servis>/sparepart/hapus/<int:id_detail_sparepart>')
def hapus_sparepart_servis(id_servis, id_detail_sparepart):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Mengambil informasi detail sparepart
        cursor.execute("""
            SELECT id_sparepart, jumlah
            FROM dbo.detail_sparepart
            WHERE id_detail_sparepart = ?
              AND id_servis = ?
        """, (id_detail_sparepart, id_servis))

        detail = cursor.fetchone()

        if detail is None:
            abort(404)

        id_sparepart = detail[0]
        jumlah = detail[1]

        # Mengembalikan stok sparepart
        cursor.execute("""
            UPDATE dbo.sparepart
            SET stok = stok + ?
            WHERE id_sparepart = ?
        """, (jumlah, id_sparepart))

        # Menghapus detail pemakaian
        cursor.execute("""
            DELETE FROM dbo.detail_sparepart
            WHERE id_detail_sparepart = ?
              AND id_servis = ?
        """, (id_detail_sparepart, id_servis))

        conn.commit()

        flash("Sparepart berhasil dihapus dan stok dikembalikan!", "success")

        return redirect(url_for(
            'detail_servis',
            id_servis=id_servis
        ))

    except Exception as e:

        conn.rollback()
        print("ERROR HAPUS SPAREPART:", e)

        return f"Terjadi kesalahan: {e}"

    finally:

        cursor.close()
        conn.close()

# menampilkan halaman pembayaran
@app.route('/servis/<int:id_servis>/pembayaran')
def halaman_pembayaran(id_servis):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Mengambil informasi transaksi
        cursor.execute("""
            SELECT
                id_servis,
                no_servis,
                status_servis
            FROM dbo.servis
            WHERE id_servis = ?
        """, (id_servis,))

        servis = cursor.fetchone()

        if servis is None:
            abort(404)

        # Mengecek apakah sudah ada pembayaran
        cursor.execute("""
            SELECT id_pembayaran
            FROM dbo.pembayaran
            WHERE id_servis = ?
        """, (id_servis,))

        pembayaran = cursor.fetchone()

        if pembayaran is not None:
            flash("Transaksi ini sudah memiliki pembayaran.", "warning")
            return redirect(url_for(
                'detail_servis',
                id_servis=id_servis
            ))

        # Menghitung total layanan
        cursor.execute("""
            SELECT COALESCE(
                SUM(jumlah * harga_saat_servis), 0
            )
            FROM dbo.detail_servis
            WHERE id_servis = ?
        """, (id_servis,))

        total_layanan = cursor.fetchone()[0]

        # Menghitung total sparepart
        cursor.execute("""
            SELECT COALESCE(
                SUM(jumlah * harga_saat_pakai), 0
            )
            FROM dbo.detail_sparepart
            WHERE id_servis = ?
        """, (id_servis,))

        total_sparepart = cursor.fetchone()[0]

        total_bayar = total_layanan + total_sparepart

        return render_template(
            'pembayaran.html',
            servis=servis,
            total_layanan=total_layanan,
            total_sparepart=total_sparepart,
            total_bayar=total_bayar
        )

    finally:
        cursor.close()
        conn.close()

# menyimpan pembayaran
@app.route('/servis/<int:id_servis>/pembayaran/simpan',
           methods=['POST'])
def simpan_pembayaran(id_servis):

    jumlah_dibayar = request.form['jumlah_dibayar']
    metode_bayar = request.form['metode_bayar']

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        # Mengambil status transaksi
        cursor.execute("""
            SELECT status_servis
            FROM dbo.servis
            WHERE id_servis = ?
        """, (id_servis,))

        servis = cursor.fetchone()

        if servis is None:
            abort(404)

        if servis[0] == 'Selesai':
            return "Transaksi servis sudah selesai"

        # Menghitung total layanan
        cursor.execute("""
            SELECT COALESCE(
                SUM(jumlah * harga_saat_servis), 0
            )
            FROM dbo.detail_servis
            WHERE id_servis = ?
        """, (id_servis,))

        total_layanan = cursor.fetchone()[0]

        # Menghitung total sparepart
        cursor.execute("""
            SELECT COALESCE(
                SUM(jumlah * harga_saat_pakai), 0
            )
            FROM dbo.detail_sparepart
            WHERE id_servis = ?
        """, (id_servis,))

        total_sparepart = cursor.fetchone()[0]

        total_bayar = total_layanan + total_sparepart

        # Menghitung uang dan kembalian
        try:
            jumlah_dibayar = Decimal(jumlah_dibayar)
        except InvalidOperation:
            return "Jumlah pembayaran tidak valid!"

        if not jumlah_dibayar.is_finite() or jumlah_dibayar <= 0:
            return "Jumlah pembayaran harus lebih dari 0!"

        if jumlah_dibayar < total_bayar:
            return "Uang pembayaran tidak mencukupi!"

        kembalian = jumlah_dibayar - total_bayar

        # Menyimpan pembayaran
        cursor.execute("""
            INSERT INTO dbo.pembayaran
            (
                id_servis,
                tanggal_bayar,
                total_bayar,
                jumlah_dibayar,
                kembalian,
                metode_bayar,
                status_bayar
            )
            VALUES (?, SYSDATETIME(), ?, ?, ?, ?, ?)
        """, (
            id_servis,
            total_bayar,
            jumlah_dibayar,
            kembalian,
            metode_bayar,
            'Lunas'
        ))

        # Mengubah status servis
        cursor.execute("""
            UPDATE dbo.servis
            SET status_servis = 'Selesai'
            WHERE id_servis = ?
        """, (id_servis,))

        conn.commit()

        flash("Pembayaran berhasil disimpan!", "success")

        return redirect(url_for(
            'detail_servis',
            id_servis=id_servis
        ))

    except Exception as e:

        conn.rollback()
        print("ERROR PEMBAYARAN:", e)

        return f"Terjadi kesalahan: {e}"

    finally:

        cursor.close()
        conn.close()

# mendaftrarkan servis
@app.route('/servis')
def daftar_servis():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.id_servis,
            s.no_servis,
            s.tanggal_servis,
            k.no_polisi,
            k.merk,
            k.model,
            m.nama_mekanik,
            s.status_servis
        FROM dbo.servis s
        JOIN dbo.kendaraan k
            ON s.id_kendaraan = k.id_kendaraan
        JOIN dbo.mekanik m
            ON s.id_mekanik = m.id_mekanik
        ORDER BY s.id_servis DESC
    """)

    servis = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'daftar_servis.html',
        servis=servis
    )

# route buat tes bug
@app.route('/tes_database')
def tes_database():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM dbo.stok_masuk
    """)

    jumlah = cursor.fetchone()[0]

    cursor.execute("""
        SELECT id_sparepart, nama_sparepart, stok
        FROM dbo.sparepart
        WHERE id_sparepart = 4
    """)

    sparepart = cursor.fetchone()

    cursor.close()
    conn.close()

    return f"""
        Jumlah stok masuk: {jumlah}<br>
        Data sparepart: {sparepart}
    """

# Route untuk mengetes koneksi database
@app.route("/test-db")
def test_db():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT DB_NAME()")
        nama_database = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pelanggan")
        jumlah_pelanggan = cursor.fetchone()[0]

        cursor.close()
        connection.close()

        return (
            f"Koneksi database berhasil!<br>"
            f"Database: {nama_database}<br>"
            f"Jumlah pelanggan: {jumlah_pelanggan}"
        )

    except Exception as e:
        return f"Koneksi database gagal: {e}"

with app.test_request_context():
    print("TEST ENDPOINT:", url_for('layanan'))
if __name__ == "__main__":
    app.run(debug=True)
