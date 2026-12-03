<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://127.0.0.1:8000/api/books'

// State utama
const books = ref([])
const isLoading = ref(false)
const errorMessage = ref('')
const searchQuery = ref('')
const sortOrder = ref('asc') // 'asc' (A-Z) atau 'desc' (Z-A)

// State Form Tambah & Edit
const isFormVisible = ref(false)
const editingId = ref(null)
const formData = ref({
  judul: '',
  penulis: '',
  kategori: '',
  stok: 1
})
const isSubmitting = ref(false)

// Ambang batas status stok:
// 0 = Stok Habis | 1 - 3 = Menipis | >= 4 = Tersedia
const getStockStatus = (stok) => {
  if (stok === 0) return { label: 'Stok Habis', className: 'badge-danger' }
  if (stok <= 3) return { label: 'Menipis', className: 'badge-warning' }
  return { label: 'Tersedia', className: 'badge-success' }
}

// 1. Computed Pencarian (judul atau penulis)
const filteredBooks = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  if (!q) return books.value
  return books.value.filter(
    (book) =>
      book.judul.toLowerCase().includes(q) ||
      book.penulis.toLowerCase().includes(q)
  )
})

// 2. Computed Berantai Pengurutan A-Z / Z-A berdasarkan judul
const sortedBooks = computed(() => {
  return [...filteredBooks.value].sort((a, b) => {
    const comparison = a.judul.localeCompare(b.judul, 'id', { sensitivity: 'base' })
    return sortOrder.value === 'asc' ? comparison : -comparison
  })
})

// 3. Computed 4 Tile Statistik
const totalBuku = computed(() => books.value.length)

const stokKritisCount = computed(() =>
  books.value.filter((b) => b.stok <= 3).length
)

const jumlahKategori = computed(() => {
  const kategoriUnik = new Set(books.value.map((b) => b.kategori.trim().toLowerCase()))
  return kategoriUnik.size
})

const totalEksemplar = computed(() =>
  books.value.reduce((total, b) => total + Number(b.stok), 0)
)

// 4. Computed Bonus: Visualisasi Stok per Kategori (CSS Bar)
const categoryStats = computed(() => {
  const grouped = books.value.reduce((acc, book) => {
    const kat = book.kategori.trim()
    acc[kat] = (acc[kat] || 0) + Number(book.stok)
    return acc
  }, {})

  const entries = Object.entries(grouped).map(([kategori, totalStok]) => ({
    kategori,
    totalStok
  }))

  const maxStok = entries.reduce((max, item) => Math.max(max, item.totalStok), 0)

  return entries
    .sort((a, b) => b.totalStok - a.totalStok)
    .map((item) => ({
      ...item,
      percentage: maxStok > 0 ? Math.round((item.totalStok / maxStok) * 100) : 0
    }))
})

// --- Operasi Fetch API ---
const fetchBooks = async () => {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const response = await fetch(API_URL)
    if (!response.ok) {
      throw new Error(`Gagal memuat data (Status: ${response.status})`)
    }
    books.value = await response.json()
  } catch (err) {
    errorMessage.value = err.message || 'Tidak dapat terhubung ke server backend.'
  } finally {
    isLoading.value = false
  }
}

const openAddForm = () => {
  editingId.value = null
  formData.value = { judul: '', penulis: '', kategori: '', stok: 1 }
  isFormVisible.value = true
}

const openEditForm = (book) => {
  editingId.value = book.id
  formData.value = {
    judul: book.judul,
    penulis: book.penulis,
    kategori: book.kategori,
    stok: book.stok
  }
  isFormVisible.value = true
}

const cancelForm = () => {
  isFormVisible.value = false
  editingId.value = null
}

const handleSubmit = async () => {
  isSubmitting.value = true
  errorMessage.value = ''
  try {
    const payload = {
      judul: formData.value.judul.trim(),
      penulis: formData.value.penulis.trim(),
      kategori: formData.value.kategori.trim(),
      stok: parseInt(formData.value.stok, 10)
    }

    const isEdit = editingId.value !== null
    const url = isEdit ? `${API_URL}/${editingId.value}` : API_URL
    const method = isEdit ? 'PUT' : 'POST'

    const response = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })

    if (!response.ok) {
      const errData = await response.json()
      throw new Error(errData.detail?.[0]?.msg || errData.detail || 'Gagal menyimpan data buku')
    }

    await fetchBooks()
    cancelForm()
  } catch (err) {
    alert(`Terjadi kesalahan: ${err.message}`)
  } finally {
    isSubmitting.value = false
  }
}

const handleDelete = async (book) => {
  const konfirmasi = confirm(`Yakin ingin menghapus buku "${book.judul}"?`)
  if (!konfirmasi) return

  try {
    const response = await fetch(`${API_URL}/${book.id}`, {
      method: 'DELETE'
    })
    if (!response.ok) {
      throw new Error('Gagal menghapus buku dari server')
    }
    await fetchBooks()
  } catch (err) {
    alert(`Error: ${err.message}`)
  }
}

const toggleSort = () => {
  sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
}

onMounted(() => {
  fetchBooks()
})
</script>

<template>
  <div class="container">
    <header class="header">
      <div>
        <h1>Dashboard Perpustakaan</h1>
        <p class="subtitle">Sistem Manajemen Koleksi Buku — NIM 25120400017</p>
      </div>
      <button class="btn btn-primary" @click="openAddForm">
        + Tambah Buku
      </button>
    </header>

    <!-- 4 Tile Ringkasan -->
    <section class="stats-grid">
      <div class="stat-card">
        <span class="stat-label">Total Buku</span>
        <strong class="stat-value">{{ totalBuku }}</strong>
        <span class="stat-desc">Judul terdaftar</span>
      </div>
      <div class="stat-card stat-alert">
        <span class="stat-label">Stok Menipis + Habis</span>
        <strong class="stat-value">{{ stokKritisCount }}</strong>
        <span class="stat-desc">Perlu pengadaan (stok ≤ 3)</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">Jumlah Kategori</span>
        <strong class="stat-value">{{ jumlahKategori }}</strong>
        <span class="stat-desc">Kategori unik</span>
      </div>
      <div class="stat-card">
        <span class="stat-label">Total Eksemplar</span>
        <strong class="stat-value">{{ totalEksemplar }}</strong>
        <span class="stat-desc">Unit fisik tersedia</span>
      </div>
    </section>

    <!-- Form Tambah / Edit Buku -->
    <section v-if="isFormVisible" class="form-panel">
      <h2>{{ editingId ? 'Edit Data Buku' : 'Tambah Buku Baru' }}</h2>
      <form @submit.prevent="handleSubmit" class="book-form">
        <div class="form-group">
          <label>Judul Buku</label>
          <input v-model="formData.judul" type="text" required placeholder="Contoh: Pemrograman Web Modern" />
        </div>
        <div class="form-group">
          <label>Penulis</label>
          <input v-model="formData.penulis" type="text" required placeholder="Contoh: Budi Raharjo" />
        </div>
        <div class="form-group">
          <label>Kategori</label>
          <input v-model="formData.kategori" type="text" required placeholder="Contoh: Pemrograman" />
        </div>
        <div class="form-group">
          <label>Stok (Eksemplar)</label>
          <input v-model.number="formData.stok" type="number" min="0" required />
        </div>
        <div class="form-actions">
          <button type="submit" class="btn btn-primary" :disabled="isSubmitting">
            {{ isSubmitting ? 'Menyimpan...' : 'Simpan' }}
          </button>
          <button type="button" class="btn btn-secondary" @click="cancelForm">Batal</button>
        </div>
      </form>
    </section>

    <!-- Toolbar Pencarian & Pengurutan -->
    <section class="toolbar">
      <input
        v-model="searchQuery"
        type="text"
        class="search-input"
        placeholder="Cari berdasarkan judul buku atau nama penulis..."
      />
      <button class="btn btn-outline" @click="toggleSort">
        Urutkan Judul: {{ sortOrder === 'asc' ? 'A - Z ↑' : 'Z - A ↓' }}
      </button>
    </section>

    <!-- Status UI: Loading / Error / Kosong / Tabel Data -->
    <section class="content-card">
      <div v-if="isLoading" class="state-box">
        <p>Memuat data buku dari server...</p>
      </div>

      <div v-else-if="errorMessage" class="state-box state-error">
        <p>{{ errorMessage }}</p>
        <button class="btn btn-primary" @click="fetchBooks">Coba Lagi</button>
      </div>

      <div v-else-if="sortedBooks.length === 0" class="state-box">
        <p>Tidak ada buku yang sesuai dengan kata kunci "{{ searchQuery }}".</p>
      </div>

      <div v-else class="table-wrapper">
        <table class="book-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Judul Buku</th>
              <th>Penulis</th>
              <th>Kategori</th>
              <th>Stok</th>
              <th>Status</th>
              <th>Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="book in sortedBooks" :key="book.id">
              <td>#{{ book.id }}</td>
              <td class="font-medium">{{ book.judul }}</td>
              <td>{{ book.penulis }}</td>
              <td><span class="category-tag">{{ book.kategori }}</span></td>
              <td>{{ book.stok }}</td>
              <td>
                <span class="badge" :class="getStockStatus(book.stok).className">
                  {{ getStockStatus(book.stok).label }}
                </span>
              </td>
              <td class="action-cell">
                <button class="btn-sm btn-edit" @click="openEditForm(book)">Edit</button>
                <button class="btn-sm btn-delete" @click="handleDelete(book)">Hapus</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- Fitur Bonus: Visualisasi Ringkasan Stok per Kategori (CSS Bar) -->
    <section v-if="!isLoading && !errorMessage && categoryStats.length > 0" class="chart-card">
      <h2>Ringkasan Stok per Kategori</h2>
      <div class="bar-list">
        <div v-for="item in categoryStats" :key="item.kategori" class="bar-item">
          <div class="bar-header">
            <span>{{ item.kategori }}</span>
            <strong>{{ item.totalStok }} eksemplar</strong>
          </div>
          <div class="bar-track">
            <div class="bar-fill" :style="{ width: item.percentage + '%' }"></div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>