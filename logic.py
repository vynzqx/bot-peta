import sqlite3
import matplotlib

matplotlib.use('Agg')  # Menginstal backend Matplotlib untuk menyimpan file dalam memori tanpa menampilkan jendela
import matplotlib.pyplot as plt
import cartopy.crs as ccrs  # Mengimpor modul yang akan memungkinkan kita bekerja dengan proyeksi peta

class DB_Map():
    def __init__(self, database):
        self.database = database  # Menginisiasi jalur database

    def create_user_table(self):
        conn = sqlite3.connect(self.database)  # Menghubungkan ke database
        with conn:
            # Membuat tabel, jika tidak ada, untuk menyimpan kota pengguna
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id TEXT,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
            conn.commit()  # Menyimpan perubahan

    def add_city(self, user_id, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            # Mencari kota dalam database berdasarkan nama
            cursor.execute("SELECT id FROM cities WHERE city=?", (city_name,))
            city_data = cursor.fetchone()
            if city_data:
                city_id = city_data[0]
                # Menambahkan kota ke daftar kota pengguna
                conn.execute('INSERT INTO users_cities VALUES (?, ?)', (user_id, city_id))
                conn.commit()
                return 1  # Menunjukkan bahwa operasi berhasil
            else:
                return 0  # Menunjukkan bahwa kota tidak ditemukan

    def select_cities(self, user_id):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            # Memilih semua kota pengguna
            cursor.execute('''SELECT cities.city 
                            FROM users_cities  
                            JOIN cities ON users_cities.city_id = cities.id
                            WHERE users_cities.user_id = ?''', (user_id,))
            cities = [row[0] for row in cursor.fetchall()]
            return cities  # Mengembalikan daftar kota pengguna

    def get_coordinates(self, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            # Mendapatkan koordinat kota berdasarkan nama
            cursor.execute('''SELECT lat, lng
                            FROM cities  
                            WHERE city = ?''', (city_name,))
            coordinates = cursor.fetchone()
            return coordinates  # Mengembalikan koordinat kota

    def create_graph(self, path, cities):
        ## Membuat kanvas peta
        fig = plt.figure(figsize=(10, 5))
        ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
        ax.stock_img()       # Menampilkan gambar latar bumi
        ax.coastlines()      # Menampilkan garis pantai

        # Memasukkan setiap kota ke dalam peta
        for city in cities:
            coords = self.get_coordinates(city)
            if coords:
                lat, lng = coords
                # Titik kota
                ax.plot(lng, lat, 'ro', transform=ccrs.PlateCarree())
                # Label nama kota
                ax.text(lng + 2, lat - 2, city, transform=ccrs.PlateCarree(), fontsize=10, color='black', weight='bold')

        # Menyimpan dan menutup plot
        plt.savefig(path, bbox_inches='tight')
        plt.close(fig)

    def draw_distance(self, city1, city2):
        # Mengambil koordinat kedua kota
        coords1 = self.get_coordinates(city1)
        coords2 = self.get_coordinates(city2)

        # Jika salah satu kota tidak ada di database, batalkan
        if not coords1 or not coords2:
            return False 

        lat1, lng1 = coords1
        lat2, lng2 = coords2

        # Membuat kanvas peta
        fig = plt.figure(figsize=(10, 5))
        ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
        ax.stock_img()
        ax.coastlines()

        # Menggambar titik kota
        ax.plot([lng1, lng2], [lat1, lat2], 'ro', transform=ccrs.PlateCarree())
        
        # Memberikan label nama kota
        ax.text(lng1 + 2, lat1 - 2, city1, transform=ccrs.PlateCarree(), fontsize=10, weight='bold')
        ax.text(lng2 + 2, lat2 - 2, city2, transform=ccrs.PlateCarree(), fontsize=10, weight='bold')

        # Menggambar garis rute antar kota (menggunakan Geodetic agar akurat)
        ax.plot([lng1, lng2], [lat1, lat2], color='blue', linewidth=2, marker='o', transform=ccrs.Geodetic())

        # Menyimpan dan menutup plot
        plt.savefig(path, bbox_inches='tight')
        plt.close(fig)
        return True


if __name__ == "__main__":
    m = DB_Map("database.db")  # Membuat objek yang akan berinteraksi dengan database
    m.create_user_table()   # Membuat tabel dengan kota pengguna, jika tidak sudah ada