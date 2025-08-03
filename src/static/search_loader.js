// Modern UI loader and mock progress for case search
const resultDiv = document.getElementById('result');
const errorDiv = document.getElementById('error');

let progressInterval = null;
let progressStep = 0;
const progressMessages = [
  '� Searching year...',
  '✅ Year matched.',
  '🔎 Searching case type...',
  '✅ Case type matched.',
  '� Searching case ID...',
  '✅ Case ID matched.',
  '⏳ Fetching result...'
];

function startMockProgress() {
  if (!resultDiv) return;
  // Always clear and show loader
  resultDiv.style.display = 'block';
  resultDiv.innerHTML = `<div class="loader"></div><div id="progressMsg" style="margin-top:12px;font-size:17px;color:#444;text-align:center;"></div>`;
  progressStep = 0;
  updateProgressMsg();
  // Remove any previous error
  if (errorDiv) errorDiv.textContent = '';
  // Ensure loader is visible even if previous result was present
  resultDiv.style.visibility = 'visible';
  progressInterval = setInterval(() => {
    if (progressStep < progressMessages.length - 1) {
      progressStep++;
      updateProgressMsg();
    }
    // If at last message, stay there until stopped
  }, 2000);
}

function updateProgressMsg() {
  const msgDiv = document.getElementById('progressMsg');
  if (msgDiv) msgDiv.textContent = progressMessages[progressStep];
}

function stopMockProgress() {
  if (progressInterval) clearInterval(progressInterval);
  progressInterval = null;
}

// Loader CSS (inject if not present)
(function(){
  if (!document.getElementById('modernLoaderStyle')) {
    const style = document.createElement('style');
    style.id = 'modernLoaderStyle';
    style.innerHTML = `
      .loader {
        border: 6px solid #f3f3f3;
        border-top: 6px solid #667eea;
        border-radius: 50%;
        width: 48px;
        height: 48px;
        animation: spin 1s linear infinite;
        margin: 0 auto;
      }
      @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
      }
    `;
    document.head.appendChild(style);
  }
})();

// Export for use in HTML
window.startMockProgress = startMockProgress;
window.stopMockProgress = stopMockProgress;
