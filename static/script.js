// File: static/script.js

// Global variables for log management
let socket = null;
let isLogCollapsed = false;
let allLogsVisible = false;
let allLogs = [];

// Initialize WebSocket connection
function initializeSocket() {
  socket = io('/logs');
  
  socket.on('connect', () => {
    console.log('Connected to log stream');
  });
  
  socket.on('disconnect', () => {
    console.log('Disconnected from log stream');
  });
  
  socket.on('new_log', (data) => {
    allLogs.push(data.message);
    // Keep only last 100 logs to prevent memory issues
    if (allLogs.length > 100) {
      allLogs.shift();
    }
    displayLogs(allLogs);
  });
  
  socket.on('all_logs', (data) => {
    allLogs = data.logs || [];
    displayLogs(allLogs);
  });
  
  socket.on('logs_cleared', () => {
    allLogs = [];
    displayLogs(allLogs);
  });
  
  socket.on('processing_complete', (data) => {
    console.log('Processing complete:', data);
    // You can add visual indicators here when processing is done
  });
}

// Log display functions
function categorizeLogLine(message) {
  if (message.includes('CHECKPOINT') || message.includes('---')) {
    return 'checkpoint';
  } else if (message.includes('ERROR') || message.includes('FAILED') || message.includes('!!!!')) {
    return 'error';
  } else if (message.includes('successfully') || message.includes('complete')) {
    return 'success';
  }
  return 'normal';
}

function displayLogs(logs) {
  const logContainer = document.getElementById('log-container');
  const logVisible = document.getElementById('log-visible');
  const logHidden = document.getElementById('log-hidden');
  const showMore = document.getElementById('show-more');
  const hiddenCount = document.getElementById('hidden-count');

  if (!logs || logs.length === 0) {
    logContainer.style.display = 'none';
    return;
  }

  logContainer.style.display = 'block';

  // Show last 5 logs in visible area, rest in hidden
  const visibleLogs = logs.slice(-5);
  const hiddenLogs = logs.slice(0, -5);

  // Clear previous content
  logVisible.innerHTML = '';
  logHidden.innerHTML = '';

  // Add visible logs
  visibleLogs.forEach(log => {
    const logLine = document.createElement('div');
    logLine.className = `log-line ${categorizeLogLine(log)}`;
    logLine.textContent = log;
    logVisible.appendChild(logLine);
  });

  // Add hidden logs
  if (hiddenLogs.length > 0) {
    hiddenLogs.forEach(log => {
      const logLine = document.createElement('div');
      logLine.className = `log-line ${categorizeLogLine(log)}`;
      logLine.textContent = log;
      logHidden.appendChild(logLine);
    });

    hiddenCount.textContent = hiddenLogs.length;
    showMore.style.display = 'block';
  } else {
    showMore.style.display = 'none';
  }

  // Auto-scroll to bottom of visible logs
  logVisible.scrollTop = logVisible.scrollHeight;
}

function toggleLogs() {
  const logContent = document.getElementById('log-content');
  const logToggle = document.getElementById('log-toggle');
  
  isLogCollapsed = !isLogCollapsed;
  
  if (isLogCollapsed) {
    logContent.style.display = 'none';
    logToggle.innerHTML = '<i class="fas fa-chevron-right"></i>';
    logToggle.classList.add('collapsed');
  } else {
    logContent.style.display = 'block';
    logToggle.innerHTML = '<i class="fas fa-chevron-down"></i>';
    logToggle.classList.remove('collapsed');
  }
}

function toggleAllLogs() {
  const logHidden = document.getElementById('log-hidden');
  const showMore = document.getElementById('show-more');
  
  allLogsVisible = !allLogsVisible;
  
  if (allLogsVisible) {
    logHidden.style.display = 'block';
    logHidden.classList.add('expanded');
    showMore.innerHTML = '<i class="fas fa-minus-circle"></i> Show less...';
  } else {
    logHidden.style.display = 'none';
    logHidden.classList.remove('expanded');
    const hiddenCount = document.getElementById('hidden-count');
    showMore.innerHTML = `<i class="fas fa-plus-circle"></i> Show <span id="hidden-count">${hiddenCount.textContent}</span> more lines...`;
  }
}

// Main form submission handler
document
  .getElementById("model-form")
  .addEventListener("submit", async function (e) {
    e.preventDefault(); // Stop the form from submitting normally

    const form = e.target;
    const formData = new FormData(form);

    const loader = document.getElementById("loader");
    const resultContainer = document.getElementById("result-container");
    const resultImage = document.getElementById("result-image");
    const logContainer = document.getElementById("log-container");

    // Hide old results and show loader
    resultContainer.style.display = "none";
    logContainer.style.display = "none";
    loader.style.display = "block";

    // Reset log state
    isLogCollapsed = false;
    allLogsVisible = false;
    allLogs = [];

    // Clear logs on server
    if (socket && socket.connected) {
      socket.emit('clear_logs');
    }

    try {
      const response = await fetch("/process", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      // Hide loader
      loader.style.display = "none";

      if (response.ok) {
        // Success! Show the result
        resultImage.src = data.result_path; // The path from our API
        resultContainer.style.display = "block";
      } else {
        // Handle API error
        alert("Error: " + data.error);
      }
    } catch (error) {
      // Handle network error
      loader.style.display = "none";
      alert("An unexpected error occurred. Check the console.");
      console.error(error);
    }
  });

// Initialize WebSocket when page loads
document.addEventListener('DOMContentLoaded', function() {
  initializeSocket();
});

// Make functions globally available for onclick handlers
window.toggleLogs = toggleLogs;
window.toggleAllLogs = toggleAllLogs;
