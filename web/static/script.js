/**
 * TradeCLI Futures Bot Dashboard JS
 * Manages form state, trades execution, logs polling and dynamic HTML updates.
 */

document.addEventListener("DOMContentLoaded", () => {
    // API base URL configuration (empty for relative hosting on same server)
    const API_BASE = "";

    // DOM ELEMENTS
    const configStatusCard = document.getElementById("config-status-card");
    const targetNetwork = document.getElementById("target-network");
    const apiKeyBadge = document.getElementById("api-key-badge");
    const symbolSelect = document.getElementById("symbol-select");
    
    const sideButtons = document.querySelectorAll(".side-btn");
    const typeButtons = document.querySelectorAll(".type-btn");
    const priceGroup = document.getElementById("price-group");
    const priceInput = document.getElementById("price-input");
    const qtyInput = document.getElementById("qty-input");
    
    const orderForm = document.getElementById("order-form");
    const submitBtn = document.getElementById("submit-btn");
    const btnText = document.getElementById("btn-text");
    
    const historyBody = document.getElementById("history-body");
    const noOrdersRow = document.getElementById("no-orders-row");
    const historyCount = document.getElementById("history-count");
    
    const consoleBox = document.getElementById("console-box");
    const autoRefreshLogs = document.getElementById("auto-refresh-logs");
    const refreshLogsBtn = document.getElementById("refresh-logs-btn");
    
    const toast = document.getElementById("toast");
    const toastTitle = document.getElementById("toast-title");
    const toastMessage = document.getElementById("toast-message");

    // STATE VARIABLES
    let currentSide = "BUY";
    let currentType = "MARKET";
    let ordersList = [];
    let logIntervalId = null;

    // 1. INITIAL SETUP
    fetchConfig();
    fetchSymbols();
    fetchLogs();
    startLogPolling();

    // 2. TOGGLE EVENT LISTENERS
    // Side Buttons (BUY / SELL)
    sideButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            sideButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            currentSide = btn.getAttribute("data-side");
            
            // Update button label theme
            if (currentSide === "BUY") {
                submitBtn.className = "submit-btn buy-theme";
                btnText.textContent = `Execute BUY Order`;
            } else {
                submitBtn.className = "submit-btn sell-theme";
                btnText.textContent = `Execute SELL Order`;
            }
        });
    });

    // Order Type Buttons (MARKET / LIMIT)
    typeButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            typeButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            currentType = btn.getAttribute("data-type");

            if (currentType === "LIMIT") {
                priceGroup.classList.remove("disabled");
                priceInput.setAttribute("required", "required");
            } else {
                priceGroup.classList.add("disabled");
                priceInput.removeAttribute("required");
                priceInput.value = ""; // Clear price
            }
        });
    });

    // 3. LOG POLLING CONTROLLER
    autoRefreshLogs.addEventListener("change", () => {
        if (autoRefreshLogs.checked) {
            startLogPolling();
        } else {
            stopLogPolling();
        }
    });

    refreshLogsBtn.addEventListener("click", () => {
        fetchLogs();
    });

    // 4. API REQUEST CALLS

    // Load server config settings
    async function fetchConfig() {
        try {
            const res = await fetch(`${API_BASE}/api/config`);
            const data = await res.json();
            
            if (data.status === "ready") {
                configStatusCard.classList.remove("error");
                targetNetwork.textContent = data.target;
                apiKeyBadge.textContent = `API Key: ${data.api_key}`;
                apiKeyBadge.className = "api-key-badge";
            } else {
                configStatusCard.classList.add("error");
                targetNetwork.textContent = "Credentials Missing";
                apiKeyBadge.textContent = "Offline";
                apiKeyBadge.className = "api-key-badge error";
                showToast("Missing Configuration", data.message || "Set up API keys in your .env file.", "error");
            }
        } catch (err) {
            configStatusCard.classList.add("error");
            targetNetwork.textContent = "Connection Error";
            apiKeyBadge.textContent = "Offline";
            showToast("Server Offline", "Failed to connect to local trading bot server.", "error");
        }
    }

    // Load supported trading symbols
    async function fetchSymbols() {
        try {
            const res = await fetch(`${API_BASE}/api/symbols`);
            const data = await res.json();
            
            if (data.symbols) {
                // Keep the placeholder and add values
                symbolSelect.innerHTML = '<option value="" disabled selected>Select Symbol...</option>';
                data.symbols.forEach(sym => {
                    const opt = document.createElement("option");
                    opt.value = sym;
                    opt.textContent = sym;
                    symbolSelect.appendChild(opt);
                });
            }
        } catch (err) {
            showToast("API Error", "Failed to load supported crypto pairs.", "error");
        }
    }

    // Get log file lines
    async function fetchLogs() {
        try {
            const res = await fetch(`${API_BASE}/api/logs?lines=35`);
            const data = await res.json();
            
            if (data.logs) {
                renderLogs(data.logs);
            }
        } catch (err) {
            console.error("Failed to fetch logs:", err);
        }
    }

    // Start logs interval timer
    function startLogPolling() {
        stopLogPolling(); // Clean first
        fetchLogs();
        logIntervalId = setInterval(fetchLogs, 3000);
    }

    // Clear logs interval timer
    function stopLogPolling() {
        if (logIntervalId) {
            clearInterval(logIntervalId);
            logIntervalId = null;
        }
    }

    // 5. ORDER PLACEMENT FLOW
    orderForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        
        const symbol = symbolSelect.value;
        const qty = parseFloat(qtyInput.value);
        const price = currentType === "LIMIT" ? parseFloat(priceInput.value) : null;
        
        // Front-end sanity check
        if (!symbol) {
            showToast("Input Error", "Please select a trading pair symbol.", "error");
            return;
        }
        if (isNaN(qty) || qty <= 0) {
            showToast("Input Error", "Quantity must be greater than zero.", "error");
            return;
        }
        if (currentType === "LIMIT" && (isNaN(price) || price <= 0)) {
            showToast("Input Error", "Price must be a valid number greater than zero for Limit orders.", "error");
            return;
        }

        // Lock form during submission
        submitBtn.classList.add("loading");
        submitBtn.setAttribute("disabled", "disabled");

        const payload = {
            symbol: symbol,
            side: currentSide,
            order_type: currentType,
            quantity: qty,
            price: price
        };

        try {
            const res = await fetch(`${API_BASE}/api/order`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            
            const data = await res.json();
            
            if (res.ok) {
                // Success: Add trade row to History
                addOrderToHistory(data);
                showToast("Order Filled", `Successfully placed ${currentSide} ${symbol} order.`, "success");
                
                // Clear numeric inputs
                qtyInput.value = "";
                priceInput.value = "";
            } else {
                // Validation or API Error (e.g. code 400/502)
                const errorMsg = data.detail || "Order placement request rejected.";
                showToast("Trade Failed", errorMsg, "error");
            }
        } catch (err) {
            showToast("Network Error", "Unable to place order due to server disconnection.", "error");
        } finally {
            // Unlock form elements
            submitBtn.classList.remove("loading");
            submitBtn.removeAttribute("disabled");
            
            // Sync log window immediately
            setTimeout(fetchLogs, 1000);
        }
    });

    // 6. RENDER LOGS AND UI UPDATES

    function renderLogs(logsList) {
        // Detect if console was scrolled to the bottom before update
        const shouldScroll = consoleBox.scrollHeight - consoleBox.clientHeight <= consoleBox.scrollTop + 20;
        
        consoleBox.innerHTML = "";
        logsList.forEach(line => {
            const lineDiv = document.createElement("div");
            lineDiv.className = "console-line";
            lineDiv.textContent = line;
            
            // Match level styles
            if (line.includes("ERROR")) {
                lineDiv.classList.add("log-error");
            } else if (line.includes("INFO")) {
                lineDiv.classList.add("log-info");
            }
            
            consoleBox.appendChild(lineDiv);
        });

        // Auto-scroll to latest lines
        if (shouldScroll || consoleBox.scrollTop === 0) {
            consoleBox.scrollTop = consoleBox.scrollHeight;
        }
    }

    function addOrderToHistory(orderData) {
        const req = orderData.request;
        const resp = orderData.response;
        
        // Remove empty state indicator
        if (noOrdersRow) {
            noOrdersRow.style.display = "none";
        }
        
        // Generate timestamp
        const now = new Date();
        const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });

        // Add to global state
        ordersList.unshift({
            time: timeStr,
            symbol: req.symbol,
            side: req.side,
            type: req.type,
            qty: req.quantity,
            avgPrice: resp.avg_price,
            status: resp.status,
            orderId: resp.order_id
        });

        // Update badge count
        historyCount.textContent = `${ordersList.length} order${ordersList.length > 1 ? 's' : ''} placed`;

        // Render Row
        const row = document.createElement("tr");
        
        // Side styling
        const sideClass = req.side === "BUY" ? "text-buy" : "text-sell";
        // Status indicator
        const statusClass = `status-pill ${resp.status.toLowerCase()}`;
        
        row.innerHTML = `
            <td class="timestamp-col">${timeStr}</td>
            <td class="bold">${req.symbol}</td>
            <td class="${sideClass}">${req.side}</td>
            <td><span class="badge">${req.type}</span></td>
            <td>${req.quantity}</td>
            <td class="mono">${resp.avg_price > 0 ? resp.avg_price.toFixed(2) : "-"}</td>
            <td><span class="${statusClass}">${resp.status}</span></td>
            <td class="mono text-secondary" style="font-size: 0.75rem;">ID: ${resp.order_id}</td>
        `;

        // Insert at top of table body
        if (historyBody.firstChild) {
            historyBody.insertBefore(row, historyBody.firstChild);
        } else {
            historyBody.appendChild(row);
        }
    }

    // Toast banner display helper
    function showToast(title, message, type = "success") {
        toastTitle.textContent = title;
        toastMessage.textContent = message;
        toast.className = `toast ${type} show`;
        
        // Status iconography
        const icon = toast.querySelector(".toast-icon");
        if (type === "success") {
            icon.className = "toast-icon fa-solid fa-circle-check";
        } else {
            icon.className = "toast-icon fa-solid fa-triangle-exclamation";
        }

        // Hide after 5 seconds
        setTimeout(() => {
            toast.classList.remove("show");
        }, 5000);
    }
});
