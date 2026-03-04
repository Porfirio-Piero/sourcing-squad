# Product Requirements Document (PRD)
## SourcingSquad - Alibaba Supplier Sourcing Automation

### Problem Statement
Procurement managers spend 7+ hours sourcing suppliers from Alibaba per product. The manual workflow is:
1. Browse Alibaba, copy product info to Excel
2. Message 15+ suppliers individually with the same RFQ
3. Wait for responses (often days)
4. Copy responses back to Excel
5. Manually compare quotes side-by-side
6. Calculate landed costs manually

This happens 2x per month = 14 hours of tedious work.

### Solution
Chrome extension + simple backend that automates the entire sourcing workflow:
- One-click extract supplier/product data from Alibaba pages
- Bulk send personalized RFQs to curated supplier list
- Auto-capture and organize supplier responses
- Visual quote comparison with landed cost calculations

### Target Users
- Primary: E-commerce procurement managers, Amazon FBA sellers, D2C brands
- Secondary: Sourcing agents, small importers, product developers

### Core Features (MVP)

#### 1. Data Extraction (Chrome Extension)
- **Trigger**: One-click button on Alibaba product/search pages
- **Captures**: Product specs, images, supplier info, pricing, MOQ, certifications
- **Storage**: Local storage with export to backend

#### 2. Supplier Management
- **Shortlist**: Save vetted suppliers from browsing
- **Profiles**: Store contact info, response rate, negotiation history
- **Notes**: Add tags and internal notes per supplier

#### 3. Bulk RFQ Messaging
- **Templates**: Customizable RFQ templates
- **Personalization**: Auto-insert supplier name, product details
- **Delivery**: One-click send to multiple selected suppliers
- **Tracking**: See delivery status per supplier

#### 4. Response Tracking
- **Auto-capture**: Detect and extract quote emails/responses
- **Organization**: Group responses by product/supplier
- **Data extraction**: Parse pricing, MOQ, lead times, shipping costs
- **Funnel view**: See where each supplier is in the process

#### 5. Quote Comparison Dashboard
- **Side-by-side**: All quotes for a product in one view
- **Landed cost calculator**: Product + shipping + customs + fees
- **Sorting**: By total cost, lead time, MOQ, supplier rating
- **Export**: PDF/Excel export for stakeholders

### Technical Stack
- **Frontend**: Chrome Extension (JavaScript)
- **Backend**: Python Flask (simple REST API)
- **Database**: SQLite (local first, sync optional)
- **Hosting**: Fly.io or Railway (free tier)

### Data Schema

```json
{
  "product": {
    "id": "uuid",
    "name": "string",
    "category": "string",
    "specs": { "key": "value" },
    "target_price": "number",
    "target_quantity": "number",
    "notes": "string"
  },
  "supplier": {
    "id": "uuid",
    "alibaba_id": "string",
    "name": "string",
    "contact": { "email", "phone", "whatsapp" },
    "rating": "number",
    "years_active": "number",
    "response_rate": "number",
    "notes": "string",
    "tags": ["string"]
  },
  "sourcing_job": {
    "id": "uuid",
    "product_id": "uuid",
    "suppliers": ["uuid"],
    "status": "sourcing|running|complete",
    "created_at": "timestamp",
    "rfq_sent_at": "timestamp",
    "rfq_template": "string"
  },
  "quote": {
    "id": "uuid",
    "sourcing_job_id": "uuid",
    "supplier_id": "uuid",
    "unit_price": "number",
    "moq": "number",
    "lead_time_days": "number",
    "shipping_cost": "number",
    "payment_terms": "string",
    "notes": "string",
    "received_at": "timestamp"
  }
}
```

### User Flow

1. **Discovery** (on Alibaba)
   - Browse Alibaba for products
   - Click SourcingSquad button to extract data
   - Save to sourcing job

2. **Curation** (in extension popup)
   - Review saved suppliers
   - Add/remove from shortlist
   - Edit RFQ template

3. **Outreach** (one-click)
   - Select suppliers to contact
   - Review personalized messages
   - Send all RFQs

4. **Tracking** (auto-updates)
   - Monitor responses as they arrive
   - Parse data automatically
   - See funnel status

5. **Comparison** (dashboard)
   - View all quotes side-by-side
   - Calculate landed costs
   - Export comparison report

### Success Metrics
- **Time saved**: 7 hours → 30 minutes per sourcing cycle (93% reduction)
- **Suppliers contacted**: 15+ in one click vs individual messaging
- **Response rate**: Track improvement with personalized outreach
- **Quote accuracy**: Auto-extraction reduces data entry errors

### Competitive Advantage
- **vs Alibaba RFQ**: Curated suppliers, not spam to everyone
- **vs Manual**: Automated data extraction, no copy-paste
- **vs Spreadsheets**: Purpose-built comparison with landed costs

### Future Roadmap
- Integration with Alibaba API (when available)
- Email parsing via NLP
- Multi-market support (Amazon, Shopify)
- Team collaboration features
- Chrome extension for other B2B marketplaces (1688, Global Sources)

---
Created: 2026-03-03
Agent: Problem Scout → Product Owner
Selected: Score 10/10 from 5 discovered problems
