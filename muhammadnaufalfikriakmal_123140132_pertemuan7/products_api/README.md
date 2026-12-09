# ProductsAPI - REST API Manajemen Produk

Aplikasi backend REST API untuk pengelolaan produk yang dibangun dengan Pyramid, SQLAlchemy, Alembic, dan Marshmallow.

## Identitas Praktikan

- **Nama**: Muhammad Naufal Fikri Akmal
- **NIM**: 123140132
- **Kelas**: RA
- **Mata Kuliah**: Pemrograman Aplikasi Web (PAW) - Pertemuan 7

## Deskripsi Relasi Model

Aplikasi ini memiliki satu model utama `Product` dengan atribut:
- `id`: Primary key (auto increment)
- `name`: Nama produk (String, max 100 chars, indexed, required)
- `description`: Deskripsi produk (Text, nullable, max 500 chars)
- `price`: Harga produk (Float, required, min 0.01)
- `sku`: Stock Keeping Unit (String, max 50 chars, unique, required)
- `is_active`: Status aktif untuk soft delete (Boolean, default True)
- `created_at`: Timestamp pembuatan (DateTime, UTC)
- `updated_at`: Timestamp update terakhir (DateTime, UTC)

## Struktur Proyek

```
products_api/
├── products_api/
│   ├── __init__.py          # Entry point aplikasi Pyramid
│   ├── alembic/             # Migrasi database
│   ├── models/              # SQLAlchemy ORM Models
│   │   ├── meta.py          # Base metadata & naming convention
│   │   ├── base.py          # BaseModel abstract class
│   │   ├── product.py       # Product model
│   │   └── __init__.py      # Model registration & DB helpers
│   ├── schemas/             # Marshmallow validation schemas
│   │   ├── product.py       # ProductSchema, ProductCreateSchema, ProductUpdateSchema
│   │   └── __init__.py
│   ├── services/            # Business logic layer
│   │   ├── product.py       # ProductService
│   │   └── __init__.py
│   ├── views/               # HTTP Endpoints
│   │   ├── product.py       # CRUD endpoints
│   │   ├── cors.py          # CORS preflight handler
│   │   ├── default.py       # Home endpoint
│   │   ├── notfound.py      # 404 handler
│   │   └── __init__.py
│   ├── routes.py            # Route configuration
│   └── scripts/
│       └── initialize_db.py # Database seeding script
├── tests/                   # Unit & functional tests
│   ├── conftest.py          # Pytest fixtures
│   ├── test_views.py        # View tests
│   └── test_functional.py   # Functional API tests
├── .env                     # Environment variables (tidak di-commit)
├── development.ini          # Development config
├── testing.ini              # Testing config (SQLite)
├── production.ini           # Production config
├── pyproject.toml           # Project metadata
└── .gitignore
```

## Instalasi & Konfigurasi

### Prasyarat
- Python 3.10 - 3.13
- PostgreSQL 15/16/17 (atau Docker)
- Git

### Langkah Instalasi

1. **Clone repository & masuk ke direktori**
```bash
cd muhammadnaufalfikriakmal_123140132_pertemuan7/products_api
```

2. **Buat virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -e ".[testing]"
pip install "psycopg2-binary>=2.9.10" "python-dotenv>=1.0.0" "marshmallow>=3.19.0,<4.0.0"
```

4. **Konfigurasi database (.env)**
Buat file `.env` di root folder `products_api/`:
```env
# Konfigurasi Database
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=products_api_db

# Konfigurasi Aplikasi
APP_SECRET=supersecretkey
DEBUG=true
```

5. **Buat database PostgreSQL**
```bash
# Via psql
psql -U postgres -h localhost -c "CREATE DATABASE products_api_db;"

# Atau via Docker
docker run --name pg-products-api \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=products_api_db \
  -p 5432:5432 -d postgres:15
```

## Migrasi Database (Alembic)

```bash
# Generate migrasi awal
alembic -c development.ini revision --autogenerate -m "Create product model"

# Terapkan migrasi ke database
alembic -c development.ini upgrade head

# Verifikasi tabel
psql -U postgres -h localhost -d products_api_db -c "\dt"
```

## Menjalankan Server

```bash
# Development server
pserve development.ini
```
Server akan berjalan di `http://localhost:6543`

## Menjalankan Test (pytest)

```bash
# Jalankan semua test
pytest tests/ -v

# Atau dengan coverage
pytest tests/ --cov=products_api --cov-report=term-missing
```

## Endpoint API

| Method | Endpoint | Fungsi | Status Sukses |
|--------|----------|--------|---------------|
| GET | `/api/v1/products` | Ambil semua produk aktif | 200 OK |
| POST | `/api/v1/products` | Buat produk baru (validasi SKU unik) | 201 Created |
| GET | `/api/v1/products/{id}` | Ambil detail produk by ID | 200 OK |
| PUT | `/api/v1/products/{id}` | Update parsial produk | 200 OK |
| DELETE | `/api/v1/products/{id}` | Soft delete (is_active = False) | 204 No Content |

## Contoh Penggunaan API (curl)

```bash
# GET all products
curl -X GET http://localhost:6543/api/v1/products

# POST create product
curl -X POST http://localhost:6543/api/v1/products \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Product",
    "description": "A great new product",
    "price": 99.99,
    "sku": "NP1234",
    "is_active": true
  }'

# GET product by ID
curl -X GET http://localhost:6543/api/v1/products/1

# PUT update product
curl -X PUT http://localhost:6543/api/v1/products/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Product Name",
    "price": 109.99
  }'

# DELETE product (soft delete)
curl -X DELETE http://localhost:6543/api/v1/products/1
```

## Validasi Data (Marshmallow)

- `name`: 2-100 karakter, required
- `description`: max 500 karakter, nullable
- `price`: float, minimal 0.01, required
- `sku`: 5-50 karakter, unique, required
- `is_active`: boolean, optional
- `id`, `created_at`, `updated_at`: read-only (dump_only)

## Arsitektur Layered

```
┌─────────────────────────────────────┐
│           Views (HTTP)              │  ← Request/Response handling
├─────────────────────────────────────┤
│           Schemas (Validation)      │  ← Input/output validation
├─────────────────────────────────────┤
│           Services (Business Logic) │  ← CRUD operations, rules
├─────────────────────────────────────┤
│           Models (ORM)              │  ← Database mapping
├─────────────────────────────────────┤
│           Database (PostgreSQL)     │  ← Data persistence
└─────────────────────────────────────┘
```

## Catatan Penting

- **Soft Delete**: Penghapusan produk tidak menghapus row dari database, hanya mengubah `is_active = False`
- **CORS**: Sudah dikonfigurasi untuk mengizinkan akses dari frontend React (localhost:5173)
- **Testing**: Menggunakan SQLite in-memory untuk isolasi test
- **Environment Variables**: File `.env` tidak boleh di-commit ke Git (sudah ada di .gitignore)

## Referensi Resmi

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [Pyramid Framework Documentation](https://docs.pylonsproject.org/projects/pyramid/en/latest/)
- [Marshmallow Documentation](https://marshmallow.readthedocs.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)