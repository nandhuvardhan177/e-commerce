# E-Commerce Product Catalog and Shopping Cart System

A complete production-style full-stack application.

## Tech Stack
- **Frontend**: React, TailwindCSS, Context API, Axios
- **Backend**: Flask, SQLAlchemy, MySQL
- **Realtime**: Node.js, Socket.IO

## Features
- Browse products with filtering and search
- Persistent shopping cart
- Real-time cart synchronization
- Stock validation

## Installation

### 1. Database
Run `database/schema.sql` in MySQL.

### 2. Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### 3. Realtime Server
```bash
cd realtime-server
npm install
node server.js
```

### 4. Frontend
```bash
cd frontend
npm install
npm run dev
```
