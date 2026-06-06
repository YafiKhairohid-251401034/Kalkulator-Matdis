# 🧮 Kalkulator Kombinatorika (PyQt6)

Aplikasi **GUI berbasis Python + PyQt6** untuk menghitung berbagai konsep matematika, khususnya **kombinatorika dan peluang**, dengan tampilan modern dan penjelasan langkah per langkah.

---

## ✨ Fitur Utama

### 🔢 1. Kalkulator Standard
Kalkulator biasa dengan fitur:
- Penjumlahan (+)
- Pengurangan (-)
- Perkalian (×)
- Pembagian (÷)
- Persen (%)
- Pangkat dua (x²)
- Akar kuadrat (√x)
- Invers (1/x)
- Memory (MC, MR, M+, M-, MS)

---

### 📊 2. Mode Kombinatorika

#### 🔹 Faktorial (n!)
Menghitung nilai faktorial:
n! = 1 × 2 × 3 × ... × n

---

#### 🔹 Permutasi P(n, r)
P(n, r) = n! / (n - r)!
Digunakan untuk menghitung susunan urutan.

---

#### 🔹 Kombinasi C(n, r)
C(n, r) = n! / (r! × (n - r)!)
Digunakan untuk memilih tanpa memperhatikan urutan.

---

#### 🔹 Peluang (Probabilitas Kombinasi)
P = C(K, k) × C(N-K, r-k) / C(N, r)
Digunakan untuk soal peluang pengambilan tanpa pengembalian.

---

## 🖥️ Tampilan Aplikasi

- GUI modern menggunakan **PyQt6**
- Mode tab interaktif:
  - Standard
  - Faktorial
  - Permutasi
  - Kombinasi
  - Peluang
- Display hasil besar dan jelas
- Penjelasan langkah per langkah (step-by-step solution)
- UI clean dengan style Fusion + custom CSS

---

## ⚙️ Teknologi

- Python 3.x
- PyQt6
- math library (built-in Python)

---

## 📦 Instalasi

Clone repository ini:

```bash id="clone1"
git clone https://github.com/username/kalkulator-kombinatorika.git
cd kalkulator-kombinatorika
