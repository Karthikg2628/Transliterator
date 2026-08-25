const originalTextMap = new Map();
let originalCustomInput = "";

const BENCHMARKS = [
    {
        provider: "mock",
        label: "Mock Provider",
        accuracy: "0%",
        setup: "Very easy",
        transliteration: "No",
        notes: "Workflow validation only"
    },
    {
        provider: "python_transliterate",
        label: "Python Transliterate",
        accuracy: "70%",
        setup: "Medium",
        transliteration: "Yes",
        notes: "Open-source transliteration"
    },
    {
        provider: "argos",
        label: "Argos Translate",
        accuracy: "55%",
        setup: "Medium",
        transliteration: "No",
        notes: "Translation-focused comparison"
    },
    {
        provider: "libretranslate",
        label: "LibreTranslate",
        accuracy: "50%",
        setup: "Medium",
        transliteration: "No",
        notes: "Hosted translation candidate"
    },
    {
        provider: "icu",
        label: "ICU / PyICU",
        accuracy: "80%",
        setup: "Hard",
        transliteration: "Yes",
        notes: "High fidelity if configured"
    }
];

function renderBenchmarkTable(selectedProvider) {
    const container = document.getElementById("benchmark-table-container");
    if (!container) return;

    const table = document.createElement("table");
    table.className = "benchmark-table";

    table.innerHTML = `
        <thead>
            <tr>
                <th>Provider</th>
                <th>Accuracy</th>
                <th>Setup Effort</th>
                <th>True Transliteration</th>
                <th>Notes</th>
            </tr>
        </thead>
    `;

    const body = document.createElement("tbody");

    BENCHMARKS.forEach(item => {
        const row = document.createElement("tr");
        row.dataset.provider = item.provider;
        if (item.provider === selectedProvider) {
            row.classList.add("benchmark-row-selected");
        }

        row.innerHTML = `
            <td>${item.label}</td>
            <td>${item.accuracy}</td>
            <td>${item.setup}</td>
            <td>${item.transliteration}</td>
            <td>${item.notes}</td>
        `;

        body.appendChild(row);
    });

    table.appendChild(body);
    container.innerHTML = "";
    container.appendChild(table);
}

function highlightBenchmarkRow(provider) {
    const rows = document.querySelectorAll(".benchmark-table tbody tr");
    rows.forEach(row => {
        row.classList.toggle("benchmark-row-selected", row.dataset.provider === provider);
    });
}

function createTransliterationWidget() {
    const widget = document.createElement("div");
    widget.id = "transliteration-widget";
    widget.dataset.minimized = "false";

    widget.innerHTML = `
        <div style="
            position: fixed;
            top: 20px;
            right: 20px;
            width: 340px;
            background: white;
            border: 1px solid #ccc;
            border-radius: 10px;
            padding: 14px;
            z-index: 999999;
            box-shadow: 0 6px 20px rgba(0,0,0,0.15);
            font-family: Arial, sans-serif;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <h3 style="margin: 0;">Transliteration Validator</h3>
                <div style="display: flex; gap: 6px;">
                    <button id="widget-minimize-btn" onclick="toggleWidgetMinimize()" style="
                        background: #f0f0f0;
                        border: 1px solid #ccc;
                        border-radius: 4px;
                        padding: 4px 8px;
                        cursor: pointer;
                        font-size: 12px;
                        font-weight: bold;
                    ">−</button>
                    <button id="widget-maximize-btn" onclick="toggleWidgetMaximize()" style="
                        background: #f0f0f0;
                        border: 1px solid #ccc;
                        border-radius: 4px;
                        padding: 4px 8px;
                        cursor: pointer;
                        font-size: 12px;
                        font-weight: bold;
                        display: none;
                    ">+</button>
                </div>
            </div>

            <div id="widget-content" style="
                display: block;
            ">
                <label>Provider</label>
                <select id="translit-provider" style="width:100%; margin: 6px 0 12px;"></select>

                <label>Language</label>
                <select id="translit-language" style="width:100%; margin: 6px 0 12px;"></select>

                <label>Mode</label>
                <div style="margin: 8px 0;">
                    <label>
                        <input type="radio" name="translit-mode" value="replace" checked>
                        Replace original text
                    </label>
                    <br>
                    <label>
                        <input type="radio" name="translit-mode" value="both">
                        Original + transliteration
                    </label>
                </div>

                <button onclick="applyPageTransliteration()">Apply</button>
                <button onclick="resetPageText()">Reset</button>

                <div style="
                    margin-top: 10px;
                    padding: 8px;
                    background: #f9fafb;
                    border-radius: 6px;
                    font-size: 12px;
                    color: #555;
                ">
                    <div><b>Provider:</b> <span id="widget-provider-name">-</span></div>
                    <div><b>Executable:</b> <span id="widget-provider-executable">-</span></div>
                    <div><b>Supported Languages:</b> <span id="widget-supported-count">-</span></div>
                    <div><b>Provider Type:</b> <span id="widget-provider-type">-</span></div>
                    <div><b>True Transliteration:</b> <span id="widget-provider-true">-</span></div>
                    <div><b>Status:</b> <span id="widget-provider-status">-</span></div>
                </div>

                <p id="translit-status" style="font-size:12px; color:#555; margin-top:10px;"></p>
            </div>
        </div>
    `;

    document.body.appendChild(widget);
}

function toggleWidgetMinimize() {
    const widget = document.getElementById("transliteration-widget");
    const content = document.getElementById("widget-content");
    const minimizeBtn = document.getElementById("widget-minimize-btn");
    const maximizeBtn = document.getElementById("widget-maximize-btn");

    widget.dataset.minimized = "true";
    content.style.display = "none";
    minimizeBtn.style.display = "none";
    maximizeBtn.style.display = "block";
}

function toggleWidgetMaximize() {
    const widget = document.getElementById("transliteration-widget");
    const content = document.getElementById("widget-content");
    const minimizeBtn = document.getElementById("widget-minimize-btn");
    const maximizeBtn = document.getElementById("widget-maximize-btn");

    widget.dataset.minimized = "false";
    content.style.display = "block";
    minimizeBtn.style.display = "block";
    maximizeBtn.style.display = "none";
}

function shouldSkipNode(node) {
    const parent = node.parentElement;

    if (!parent) return true;

    const skipTags = [
        "SCRIPT",
        "STYLE",
        "TEXTAREA",
        "INPUT",
        "SELECT",
        "OPTION",
        "NOSCRIPT"
    ];

    if (skipTags.includes(parent.tagName)) return true;

    if (parent.closest("#transliteration-widget")) return true;
    if (parent.closest(".provider-card")) return true;
    if (parent.closest("label")) return true;

    if (!node.textContent.trim()) return true;

    return false;
}

function collectTextNodes() {
    const walker = document.createTreeWalker(
        document.body,
        NodeFilter.SHOW_TEXT
    );

    const nodes = [];
    let node;

    while ((node = walker.nextNode())) {
        if (!shouldSkipNode(node)) {
            nodes.push(node);
        }
    }

    return nodes;
}

function saveOriginalTexts(nodes) {
    nodes.forEach((node) => {
        if (!originalTextMap.has(node)) {
            originalTextMap.set(node, node.textContent);
        }

        if (node.parentElement) {
            node.parentElement.style.overflowWrap = "anywhere";
            node.parentElement.style.wordBreak = "normal";
            node.parentElement.style.whiteSpace = "normal";
        }
    });
}

async function loadProviders() {
    const response = await fetch("http://127.0.0.1:8000/providers");
    const data = await response.json();

    const providerSelect = document.getElementById("translit-provider");
    providerSelect.innerHTML = "";

    data.providers.forEach(provider => {
        const option = document.createElement("option");
        option.value = provider.key;
        option.innerText = provider.name;
        providerSelect.appendChild(option);
    });

    providerSelect.addEventListener("change", loadSupportedLanguages);

    await loadSupportedLanguages();
    renderBenchmarkTable(providerSelect.value);
}

async function loadSupportedLanguages() {
    const provider = document.getElementById("translit-provider").value;
    const languageSelect = document.getElementById("translit-language");

    const response = await fetch(`http://127.0.0.1:8000/supported-languages/${provider}`);
    const data = await response.json();

    languageSelect.innerHTML = "";

    if (data.status.executable === false) {
        const option = document.createElement("option");
        option.value = "";
        option.innerText = "Provider not executable";
        languageSelect.appendChild(option);
        languageSelect.disabled = true;
    } else if (data.languages.length === 0) {
        const option = document.createElement("option");
        option.value = "Not Available";
        option.innerText = "No executable languages";
        languageSelect.appendChild(option);
        languageSelect.disabled = true;
    } else {
        data.languages.forEach(language => {
            const option = document.createElement("option");
            option.value = language;
            option.innerText = language;
            languageSelect.appendChild(option);
        });
        languageSelect.disabled = false;
    }

    const pageName = document.getElementById("provider-name");
    const pageCount = document.getElementById("supported-count");
    const pageType = document.getElementById("provider-type");
    const pageTrue = document.getElementById("provider-true");
    const pageStatus = document.getElementById("provider-status");
    const widgetName = document.getElementById("widget-provider-name");
    const widgetExecutable = document.getElementById("widget-provider-executable");
    const widgetCount = document.getElementById("widget-supported-count");
    const widgetType = document.getElementById("widget-provider-type");
    const widgetTrue = document.getElementById("widget-provider-true");
    const widgetStatus = document.getElementById("widget-provider-status");

    if (pageName) pageName.innerText = provider;
    if (pageCount) pageCount.innerText = data.languages.length;
    if (pageType) pageType.innerText = data.status.provider_type || "-";
    if (pageTrue) pageTrue.innerText = data.status.is_true_transliteration ? "Yes" : "No";
    if (pageStatus) pageStatus.innerText = data.status.message;

    if (widgetName) widgetName.innerText = provider;
    if (widgetExecutable) widgetExecutable.innerText = data.status.executable ? "Yes" : "No";
    if (widgetCount) widgetCount.innerText = data.languages.length;
    if (widgetType) widgetType.innerText = data.status.provider_type || "-";
    if (widgetTrue) widgetTrue.innerText = data.status.is_true_transliteration ? "Yes" : "No";
    if (widgetStatus) widgetStatus.innerText = data.status.message;

    highlightBenchmarkRow(provider);
}

async function applyPageTransliteration() {
    const provider = document.getElementById("translit-provider").value;
    const language = document.getElementById("translit-language").value;
    const mode = document.querySelector("input[name='translit-mode']:checked").value;
    const status = document.getElementById("translit-status");

    const nodes = collectTextNodes();

    saveOriginalTexts(nodes);

    const originalTexts = nodes.map(node => originalTextMap.get(node).trim());

    const customTextarea = document.getElementById("custom-text-input");
    const hasCustomInput = customTextarea && customTextarea.value.trim().length > 0;
    if (hasCustomInput) {
        if (!originalCustomInput) {
            originalCustomInput = customTextarea.value;
        }
        originalTexts.push(customTextarea.value);
    }

    status.innerText = "Applying transliteration...";

    const response = await fetch("http://127.0.0.1:8000/transliterate/batch", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            texts: originalTexts,
            language: language,
            provider: provider
        })
    });

    const data = await response.json();

    console.log("Batch Response:", data);

    const mainResultsLength = hasCustomInput ? data.results.length - 1 : data.results.length;

    for (let index = 0; index < mainResultsLength; index++) {
        const item = data.results[index];
        if (mode === "replace") {
            nodes[index].textContent = item.transliterated;
        }

        if (mode === "both") {
            nodes[index].textContent = `${item.original} → ${item.transliterated}`;
        }
    }

    if (hasCustomInput) {
        const customResult = data.results[data.results.length - 1];
        if (customResult.success) {
            customTextarea.value = customResult.transliterated;
            const resultBox = document.getElementById("custom-translit-result");
            const resultContainer = document.getElementById("custom-translit-result-container");
            if (resultBox && resultContainer) {
                resultContainer.style.display = "block";
                resultBox.innerText = customResult.transliterated;
            }
        }
    }

    status.innerText = "Completed.";
}

function resetPageText() {
    originalTextMap.forEach((original, node) => {
        node.textContent = original;
    });

    const customTextarea = document.getElementById("custom-text-input");
    if (customTextarea && originalCustomInput) {
        customTextarea.value = originalCustomInput;
        originalCustomInput = "";
        const resultContainer = document.getElementById("custom-translit-result-container");
        if (resultContainer) resultContainer.style.display = "none";
    }

    const status = document.getElementById("translit-status");

    if (status) {
        status.innerText = "Original text restored.";
    }
}

async function applyCustomTransliteration() {
    const provider = document.getElementById("translit-provider").value;
    const language = document.getElementById("translit-language").value;
    const customTextarea = document.getElementById("custom-text-input");
    const customInput = customTextarea.value;
    const resultContainer = document.getElementById("custom-translit-result-container");
    const resultBox = document.getElementById("custom-translit-result");

    if (!customInput.trim()) {
        alert("Please enter some text to test!");
        return;
    }

    if (!originalCustomInput) {
        originalCustomInput = customInput;
    }

    resultContainer.style.display = "block";
    resultBox.innerText = "Translating/transliterating...";

    try {
        const response = await fetch("http://127.0.0.1:8000/transliterate/batch", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                texts: [customInput],
                language: language,
                provider: provider
            })
        });

        const data = await response.json();
        console.log("Custom Test Response:", data);

        if (data.results && data.results.length > 0) {
            const item = data.results[0];
            if (item.success) {
                customTextarea.value = item.transliterated;
                resultBox.innerText = item.transliterated;
            } else {
                resultBox.innerText = `Error: ${item.message || "Unknown error occurred"}`;
            }
        } else {
            resultBox.innerText = "Error: Invalid response format from backend.";
        }
    } catch (err) {
        console.error("Custom test failed:", err);
        resultBox.innerText = `Network or Server Error: ${err.message}`;
    }
}

function resetCustomInput() {
    const customTextarea = document.getElementById("custom-text-input");
    if (customTextarea && originalCustomInput) {
        customTextarea.value = originalCustomInput;
        originalCustomInput = "";
    }
    const resultContainer = document.getElementById("custom-translit-result-container");
    if (resultContainer) {
        resultContainer.style.display = "none";
    }
}

window.onload = async () => {
    createTransliterationWidget();
    await loadProviders();
};