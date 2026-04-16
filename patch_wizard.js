const fs = require('fs');

let content = fs.readFileSync('services/plania/public/wizard.html', 'utf8');

// 1. Add lock buttons
content = content.replace(
    /<button type="button" class="icon-btn ai" data-ai="([^"]+)">🤖<\/button>/g,
    '<button type="button" class="icon-btn ai" data-ai="$1">🤖</button>\n                                <button type="button" class="icon-btn lock" data-lock="$1" title="Bloquear campo">🔓</button>'
);

// 2. Add css
const cssToAdd = `
        /* --- Lock Toggle Styles --- */
        .icon-btn.lock.locked {
            color: #ef4444; /* red-500 */
        }
        
        .field-locked {
            opacity: 0.7;
            border-color: #ef4444 !important;
            background: rgba(239, 68, 68, 0.05) !important;
            cursor: not-allowed;
        }
`;
if (!content.includes('.icon-btn.lock.locked')) {
    content = content.replace(/(\.icon-btn\.future\s*{\s*opacity:\s*0\.3;\s*cursor:\s*not-allowed;\s*})/g, '$1' + cssToAdd);
}

// 3. Add JS toggle function
const jsToAdd = `
            // Lock Field Logic
            window.lockedFields = new Set();
            function toggleLock(btn, targetId) {
                const targetInput = document.getElementById(targetId) || document.getElementsByName(targetId)[0];
                if (!targetInput) return;

                if (window.lockedFields.has(targetId)) {
                    // Unlock
                    window.lockedFields.delete(targetId);
                    btn.classList.remove('locked');
                    btn.textContent = '🔓';
                    targetInput.classList.remove('field-locked');
                    if (targetInput.parentNode) {
                        targetInput.parentNode.title = "";
                    }
                } else {
                    // Lock
                    window.lockedFields.add(targetId);
                    btn.classList.add('locked');
                    btn.textContent = '🔒';
                    targetInput.classList.add('field-locked');
                    if (targetInput.parentNode) {
                        targetInput.parentNode.title = "Este campo está bloqueado para la IA";
                    }
                }
            }

            function setupLocks() {
                document.querySelectorAll('.icon-btn.lock').forEach(btn => {
                    btn.addEventListener('click', (e) => {
                        const targetId = btn.dataset.lock;
                        toggleLock(btn, targetId);
                    });
                });
            }
`;
if (!content.includes('setupLocks()')) {
    content = content.replace(
        /(} catch \(e\) { console\.warn\('No se pudo auditar IA', e\);\s*}\s*})/g,
        '$1' + jsToAdd
    );

    // Call setupLocks and add missing plania:save in init
    content = content.replace(
        /setupTooltips\(\);\s*setupFunnelCalc\(\);/g,
        "setupTooltips();\n                setupFunnelCalc();\n                setupLocks();\n                window.addEventListener('plania:save', () => { submitForm(); });"
    );
}

// 4. Overwrite parseAndFillFields and add window.MoltbotParseAndFillFields logic
const parseAndFillFixed = `            window.MoltbotParseAndFillFields = function (text) {
                // Remove generic introductions
                text = text.replace(/^(¡Excelente!|¡Claro!|¡Por supuesto!|Aquí te presento|Me complace|Con gusto).*?[\\n\\.:]/gi, '');

                const lines = text.split('\\n');
                let filled = 0;

                const patterns = [
                    /(\\w+):\\s*"([^"]+)"/g,
                    /\\[(\\w+)\\]\\s*=\\s*(.+)/g,
                    /Campo\\s+(\\w+):\\s*(.+)/gi
                ];

                const processMatch = (fieldId, value) => {
                    const field = document.getElementById(fieldId) || document.getElementsByName(fieldId)[0];
                    if (field) {
                        if (window.lockedFields && window.lockedFields.has(fieldId)) {
                            console.log('[IA] Saltando campo bloqueado:', fieldId);
                            return;
                        }
                        field.value = value;
                        field.dispatchEvent(new Event('input', { bubbles: true }));
                        
                        field.style.backgroundColor = '#e8f5e9';
                        setTimeout(() => field.style.backgroundColor = '', 1000);
                        
                        filled++;
                    }
                };

                // multi-line matches
                patterns.forEach((pattern, index) => {
                   let match;
                   while ((match = pattern.exec(text)) !== null) {
                       processMatch(match[1], match[2].trim());
                   }
                });

                // Fallback direct format like: "field_id: value" without quotes
                lines.forEach(line => {
                    const match = line.match(/^[\\-\\s\\*]*([a-zA-Z0-9_]+)[\\s]*(:|=>|=)[\\s]*(.+)$/);
                    if (match && !line.includes('"')) {
                        let value = match[3].replace(/^['"]|['"]$/g, '').trim();
                        processMatch(match[1], value);
                    }
                });

                if (filled > 0) {
                    addChatMessage(\`✅ Llené \${filled} campos en el formulario en base a la sugerencia.\`, 'assistant');
                }
            };

            function parseAndFillFields(response) {
                window.MoltbotParseAndFillFields(response);
            }
`;

if (!content.includes('window.MoltbotParseAndFillFields')) {
    // Replace original function parseAndFillFields
    const originalRegex = /function parseAndFillFields\(response\) {[\s\S]*?if \(field\) {[\s\S]*?field\.dispatchEvent[^}]*}[\s\S]*?}\s*}\);\s*}/;
    if (originalRegex.test(content)) {
        content = content.replace(originalRegex, parseAndFillFixed);
    } else {
        // More generic fallback if regex fails
        const fallbackRegex = /function parseAndFillFields\(response\) {[\s\S]*addChatMessage.*?}/;
        content = content.replace(fallbackRegex, parseAndFillFixed);
    }
}

// Map it for moltbot widget
if (!content.includes('window.Moltbot.parseAndFillFields')) {
    content = content.replace(
        /function parseAndFillFields\([\s\S]*?}\s*}/,
        "$&" + "\\n            if(!window.Moltbot) window.Moltbot = {};\\n            window.Moltbot.parseAndFillFields = window.MoltbotParseAndFillFields;"
    );
}

fs.writeFileSync('services/plania/public/wizard.html', content);
console.log('Wizard patched with locks, utf8 and plania:save');
