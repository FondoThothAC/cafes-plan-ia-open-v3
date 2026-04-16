const fs = require('fs');
let content = fs.readFileSync('services/plania/public/wizard.html', 'utf8');

const replacements = {
    'Ã³': 'ó', 'Ã¡': 'á', 'Ã©': 'é', 'Ã­': 'í', 'Ãº': 'ú',
    'Ã±': 'ñ', 'Ã‘': 'Ñ', 'Â¿': '¿', 'Â¡': '¡',
    'Ã“': 'Ó', 'Ã ': 'Á', 'Ã‰': 'É', 'Ã ': 'Í', 'Ãš': 'Ú',
    'Â©': '©', 'âœ\x8Fï¸\x8F': '✏️', 'âœ…': '✅', 'âœ\x98': '✘',
    'âœ•': '✕', 'â\x96¢': '⬢', 'Ã¼': 'ü', 'Ãœ': 'Ü',
    'Ã\x8D': 'Í', 'Ã\x93': 'Ó', 'Ã\x9A': 'Ú',
    'âŒ': '⌕', 'â\x9C”': '✔',
    'DescripciÃ³n': 'Descripción',
    'DescripciÃ"N': 'DESCRIPCIÓN',
    'Ã N': 'ÓN', 'Ã n': 'ón',
    'ï¿½': 'ó' // Sometimes it's the replacement char if it was double corrupted
};

for (const [bad, good] of Object.entries(replacements)) {
    content = content.split(bad).join(good);
}

// Clean up any remaining weird chars manually if possible
content = content.replace(/DescripciÃ"N/g, 'DESCRIPCIÓN');
content = content.replace(/Ã"N/g, 'ÓN');
content = content.replace(/Ã"n/g, 'ón');

fs.writeFileSync('services/plania/public/wizard.html', content);
console.log('Fixed encodings manually via JS');
