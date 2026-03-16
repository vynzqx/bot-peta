from config import *
from logic import *
import discord
from discord.ext import commands
from config import TOKEN

# Menginisiasi pengelola database
manager = DB_Map("database.db")

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print("Bot started")

@bot.command()
async def start(ctx: commands.Context):
    await ctx.send(f"Halo, {ctx.author.name}. Masukkan !help_me untuk mengeksplorasi daftar perintah yang tersedia")

@bot.command()
async def help_me(ctx: commands.Context):
    await ctx.send(
        "Daftar perintah yang tersedia:\n"
        "!show_city <nama_kota> - Menampilkan peta dengan kota yang ditentukan\n"
        "!show_my_cities - Menampilkan peta dengan kota yang diingat oleh pengguna\n"
        "!remember_city <nama_kota> - Menambahkan kota ke daftar kota yang diingat oleh pengguna\n"
        "!help_me - Menampilkan daftar perintah yang tersedia\n"
        # Implementasi perintah yang akan menampilkan daftar perintah yang tersedia
    )

@bot.command()
async def show_city(ctx: commands.Context, *, city_name=""):
    if not city_name:
        await ctx.send("Format tidak benar. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")
        return
    coordinates = manager.get_coordinates(city_name)  # Mendapatkan koordinat kota dari database
    if coordinates:
        # Implementasi perintah yang akan menampilkan peta dengan kota yang ditentukan
        await ctx.send(f"Koordinat kota {city_name}: {coordinates}")
    else:
        await ctx.send(f"Kota {city_name} tidak ditemukan dalam database.")
    # Implementasi perintah yang akan menampilkan peta dengan kota yang ditentukan

@bot.command()
async def show_my_cities(ctx: commands.Context):
    cities = manager.select_cities(ctx.author.id)  # Mengambil daftar kota yang diingat oleh pengguna
    if cities:
        # Implementasi perintah yang akan menampilkan peta dengan kota pengguna
        manager.create_graph(f"map_{ctx.author.id}.png", cities)
        await ctx.send(file=discord.File(f"map_{ctx.author.id}.png"))
    else:        
        await ctx.send("Kamu belum mengingat kota apapun. Gunakan perintah !remember_city <nama_kota> untuk menambahkan kota ke daftar ingatanmu.")


@bot.command()
async def remember_city(ctx: commands.Context, *, city_name=""):
    if manager.add_city(ctx.author.id, city_name):  # Memeriksa apakah kota ada dalam database; jika ya, menambahkannya ke memori pengguna
        await ctx.send(f'Kota {city_name} telah berhasil disimpan!')
    else:
        await ctx.send("Format tidak benar. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")

if __name__ == "__main__":
    bot.run(TOKEN)