// Popup script
document.addEventListener('DOMContentLoaded', async () => {
  // Load stats
  const result = await chrome.storage.local.get(['products', 'suppliers', 'jobs']);
  
  document.getElementById('product-count').textContent = (result.products || []).length;
  document.getElementById('supplier-count').textContent = (result.suppliers || []).length;
  document.getElementById('job-count').textContent = (result.jobs || []).length;

  // Export button
  document.getElementById('export-btn').addEventListener('click', async () => {
    const data = await chrome.storage.local.get(['products', 'suppliers']);
    const exportData = JSON.stringify(data, null, 2);
    const blob = new Blob([exportData], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = `sourcing-squad-export-${new Date().toISOString().split('T')[0]}.json`;
    a.click();
    
    URL.revokeObjectURL(url);
  });

  // Clear button
  document.getElementById('clear-btn').addEventListener('click', async () => {
    if (confirm('Clear all saved data?')) {
      await chrome.storage.local.set({ products: [], suppliers: [], jobs: [] });
      location.reload();
    }
  });
});
