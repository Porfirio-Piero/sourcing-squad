// Background service worker
chrome.runtime.onInstalled.addListener(() => {
  console.log('[SourcingSquad] Extension installed');
  chrome.storage.local.set({ products: [], suppliers: [], jobs: [] });
});

// Handle messages from content script and popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'saveProduct') {
    saveProduct(request.data).then(sendResponse);
    return true;
  }

  if (request.action === 'getProducts') {
    chrome.storage.local.get('products', (result) => {
      sendResponse(result.products || []);
    });
    return true;
  }

  if (request.action === 'clearProducts') {
    chrome.storage.local.set({ products: [] }, () => {
      sendResponse({ success: true });
    });
    return true;
  }
});

async function saveProduct(data) {
  try {
    const result = await chrome.storage.local.get('products');
    const products = result.products || [];
    
    // Check for duplicates
    const exists = products.some(p => p.url === data.url);
    if (exists) {
      return { success: false, error: 'Product already saved' };
    }

    products.push({
      id: generateId(),
      ...data,
      savedAt: new Date().toISOString()
    });

    await chrome.storage.local.set({ products });
    return { success: true };
  } catch (e) {
    console.error('[SourcingSquad] Save error:', e);
    return { success: false, error: e.message };
  }
}

function generateId() {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, (c) => {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}
