const fs = require('fs');

let content = fs.readFileSync('services/plania/public/wizard.html', 'utf8');

const replacements = [
    { old: 'c1_experiencia_habilidades', new: 'c1_experiencia_previa' },
    { old: 'c3_compromiso_tiempo', new: 'c3_disponibilidad_tiempo' },
    { old: 'f1_nombre_marca', new: 'f1_identidad_marca' }
];

replacements.forEach(r => {
    // Replace in ids, names, labels (for=), databindings, info buttons, tooltips
    content = content.split('id="' + r.old + '"').join('id="' + r.new + '"');
    content = content.split('name="' + r.old + '"').join('name="' + r.new + '"');
    content = content.split('for="' + r.old + '"').join('for="' + r.new + '"');
    content = content.split('data-info="' + r.old + '"').join('data-info="' + r.new + '"');
    content = content.split('data-ai="' + r.old + '"').join('data-ai="' + r.new + '"');
    content = content.split('data-lock="' + r.old + '"').join('data-lock="' + r.new + '"');
    content = content.split(r.old + ': { title:').join(r.new + ': { title:');
});

fs.writeFileSync('services/plania/public/wizard.html', content);
console.log('Fixed field IDs in wizard.html');
