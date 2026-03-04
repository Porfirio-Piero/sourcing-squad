/** @format */

// Content script for Alibaba product pages
(function () {
  if (window.hasSourcingSquad) return;
  window.hasSourcingSquad = true;

  console.log('[SourcingSquad] Content script loaded');

  // Add floating action button
  const button = document.createElement('button');
  button.id = 'sourcing-squad-btn';
  button.innerHTML = '📋 Save Product';
  button.style.cssText = `
    position: fixed;
    top: 100px;
    right: 20px;
    z-index: 10000;
    background: #FF6A00;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 12px 20px;
    font-size: 14px;
    font-weight: bold;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    transition: transform 0.2s;
  `;

  button.addEventListener('mouseenter', () => {
    button.style.transform = 'scale(1.05)';
  });
  button.addEventListener('mouseleave', () => {
    button.style.transform = 'scale(1)';
  });

  button.addEventListener('click', () => {
    const data = extractProductData();
    chrome.runtime.sendMessage({ action: 'saveProduct', data }, (response) => {
      if (response?.success) {
        button.innerHTML = '✓ Saved!';
        setTimeout(() => button.innerHTML = '📋 Save Product', 2000);
      }
    });
  });

  document.body.appendChild(button);

  // Extract product data from page
  function extractProductData() {
    const data = {
      url: window.location.href,
      timestamp: new Date().toISOString(),
      extracted: {}
    };

    try {
      // Product title
      const titleSelectors = [
        'h1[data-spm="detail_title"]',
        '.product-title',
        '[data-spm="detail_title"]',
        'h1'
      ];
      for (const sel of titleSelectors) {
        const el = document.querySelector(sel);
        if (el) {
          data.extracted.title = el.textContent.trim();
          break;
        }
      }

      // Price
      const priceSelectors = [
        '.price-range',
        '[data-spm="detail_price"]',
        '.price-original'
      ];
      for (const sel of priceSelectors) {
        const el = document.querySelector(sel);
        if (el) {
          data.extracted.price = el.textContent.trim();
          break;
        }
      }

      // MOQ
      const moqSelectors = [
        '[data-spm="detail_moq"]',
        '.moq-info'
      ];
      for (const sel of moqSelectors) {
        const el = document.querySelector(sel);
        if (el) {
          data.extracted.moq = el.textContent.trim();
          break;
        }
      }

      // Supplier info
      const supplierName = document.querySelector('.company-name, [data-spm="detail_company"]');
      if (supplierName) {
        data.extracted.supplier = { name: supplierName.textContent.trim() };
      }

      // Supplier rating
      const ratingEl = document.querySelector('.supplier-rating, .company-rating');
      if (ratingEl) {
        data.extracted.supplier.rating = ratingEl.textContent.trim();
      }

      // Images
      const images = document.querySelectorAll('.main-image img, .detail-gallery-image');
      data.extracted.images = Array.from(images).slice(0, 5).map(img => img.src);

    } catch (e) {
      console.error('[SourcingSquad] Extraction error:', e);
    }

    return data;
  }
})();
