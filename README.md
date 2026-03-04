# SourcingSquad - Alibaba Supplier Sourcing Automation

A Chrome extension + backend system that automates the tedious workflow of sourcing suppliers from Alibaba.

## Problem
Procurement managers waste 7+ hours per product sourcing from Alibaba:
- Copy product data to Excel
- Message 15+ suppliers individually
- Wait for responses
- Copy responses back to Excel
- Manually compare quotes side-by-side

## Solution
One-click automation:
1. **Data Extraction**: One-click capture from Alibaba pages
2. **Supplier Management**: Curate and organize suppliers
3. **Bulk RFQ**: Send personalized messages to multiple suppliers
4. **Response Tracking**: Auto-organize supplier replies
5. **Comparison**: Side-by-side quote comparison with landed costs

## Tech Stack
- **Chrome Extension**: JavaScript, Chrome Storage API
- **Backend**: Python Flask, SQLite
- **Hosting**: Fly.io / Railway (free tier compatible)

## Quick Start

### Chrome Extension
1. Open Chrome → Extensions → Developer mode ON
2. Load unpacked → Select `extension/` folder
3. Navigate to Alibaba product page
4. Click "📋 Save Product" button

### Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
# API runs on http://localhost:5000
```

## Project Structure
```
sourcing-squad/
├── PRD.md                  # Product Requirements Document
├── extension/              # Chrome Extension
│   ├── manifest.json
│   ├── content.js          # Alibaba page extraction
│   ├── background.js       # Service worker
│   ├── popup.html          # Extension UI
│   └── popup.js
└── backend/                # Flask API
    ├── app.py              # API endpoints
    └── requirements.txt
```

## MVP Features
✅ One-click product extraction from Alibaba
✅ Local storage (Chrome extension storage API)
✅ Data export to JSON
✅ Backend API with SQLite database
✅ Product, Supplier, Job, Quote management
✅ Quote comparison with landed cost calculations

## API Endpoints

### Products
- `GET /api/products` - List all products
- `POST /api/products` - Create product
- `GET /api/products/:id` - Get product details

### Suppliers
- `GET /api/suppliers` - List all suppliers
- `POST /api/suppliers` - Create supplier

### Sourcing Jobs
- `GET /api/jobs` - List all jobs
- `POST /api/jobs` - Create job
- `GET /api/jobs/:id/suppliers` - Get job suppliers
- `POST /api/jobs/:id/send-rfq` - Send RFQ

### Quotes
- `GET /api/jobs/:id/quotes` - List quotes for job
- `POST /api/jobs/:id/quotes` - Add quote
- `GET /api/jobs/:id/comparison` - Compare quotes with landed costs

## Database Schema

```sql
-- Products
products (id, name, category, specs, target_price, target_quantity, notes)

-- Suppliers
suppliers (id, alibaba_id, name, email, phone, whatsapp, rating, years_active, response_rate, notes, tags)

-- Sourcing Jobs
sourcing_jobs (id, product_id, status, rfq_template, created_at, rfq_sent_at)

-- Job Suppliers (junction)
job_suppliers (job_id, supplier_id, status)

-- Quotes
quotes (id, job_id, supplier_id, unit_price, moq, lead_time_days, shipping_cost, payment_terms, notes)
```

## Future Features
- Email integration (auto-parse replies)
- Landing cost calculator with customs/fees
- Multi-team collaboration
- Integration with other marketplaces (1688, Global Sources)
- Browser tabs for side-by-side comparison

---
Created: 2026-03-03
Overnight App Factory - Phase 1-2 Complete
