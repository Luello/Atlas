// Export Word (DOCX) des kits de documents, sans bibliothèque : un fichier DOCX est une archive ZIP de quelques
// fichiers XML. L'archive est écrite sans compression (méthode « stockée »), avec son CRC-32, ce que Word et
// LibreOffice lisent. Les blocs sont ceux de l'aperçu : titre, paragraphe, tableau, note, partie à compléter.

const TABLE_CRC = (() => {
	const t = new Uint32Array(256);
	for (let n = 0; n < 256; n++) {
		let c = n;
		for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
		t[n] = c >>> 0;
	}
	return t;
})();

function crc32(octets) {
	let c = 0xffffffff;
	for (const b of octets) c = TABLE_CRC[(c ^ b) & 0xff] ^ (c >>> 8);
	return (c ^ 0xffffffff) >>> 0;
}

/** Archive ZIP « stockée » : [{ nom, texte }] → Uint8Array. Date fixe : deux exports identiques sont identiques. */
export function zip(fichiers) {
	const enc = new TextEncoder();
	const parties = [];
	const central = [];
	let decalage = 0;
	for (const f of fichiers) {
		const nom = enc.encode(f.nom);
		const donnees = enc.encode(f.texte);
		const crc = crc32(donnees);
		const local = new DataView(new ArrayBuffer(30));
		local.setUint32(0, 0x04034b50, true);
		local.setUint16(4, 20, true);
		local.setUint16(8, 0, true); // stocké
		local.setUint16(10, 0, true); // heure
		local.setUint16(12, 0x5a21, true); // date fixe
		local.setUint32(14, crc, true);
		local.setUint32(18, donnees.length, true);
		local.setUint32(22, donnees.length, true);
		local.setUint16(26, nom.length, true);
		parties.push(new Uint8Array(local.buffer), nom, donnees);
		const cd = new DataView(new ArrayBuffer(46));
		cd.setUint32(0, 0x02014b50, true);
		cd.setUint16(4, 20, true);
		cd.setUint16(6, 20, true);
		cd.setUint16(12, 0, true);
		cd.setUint16(14, 0x5a21, true);
		cd.setUint32(16, crc, true);
		cd.setUint32(20, donnees.length, true);
		cd.setUint32(24, donnees.length, true);
		cd.setUint16(28, nom.length, true);
		cd.setUint32(42, decalage, true);
		central.push(new Uint8Array(cd.buffer), nom);
		decalage += 30 + nom.length + donnees.length;
	}
	const tailleCentral = central.reduce((n, p) => n + p.length, 0);
	const fin = new DataView(new ArrayBuffer(22));
	fin.setUint32(0, 0x06054b50, true);
	fin.setUint16(8, fichiers.length, true);
	fin.setUint16(10, fichiers.length, true);
	fin.setUint32(12, tailleCentral, true);
	fin.setUint32(16, decalage, true);
	const tout = [...parties, ...central, new Uint8Array(fin.buffer)];
	const sortie = new Uint8Array(tout.reduce((n, p) => n + p.length, 0));
	let i = 0;
	for (const p of tout) {
		sortie.set(p, i);
		i += p.length;
	}
	return sortie;
}

const echapper = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const run = (texte, { gras = false, italique = false, taille = null } = {}) =>
	`<w:r><w:rPr>${gras ? '<w:b/>' : ''}${italique ? '<w:i/>' : ''}${taille ? `<w:sz w:val="${taille}"/>` : ''}</w:rPr><w:t xml:space="preserve">${echapper(texte)}</w:t></w:r>`;
const para = (texte, style = null, options = {}) =>
	`<w:p>${style ? `<w:pPr><w:pStyle w:val="${style}"/></w:pPr>` : ''}${run(texte, options)}</w:p>`;

function tableau(b) {
	const cellule = (t, gras) =>
		`<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr>${para(t, null, { gras, taille: 18 })}</w:tc>`;
	const ligne = (cs, gras = false) => `<w:tr>${cs.map((c) => cellule(c, gras)).join('')}</w:tr>`;
	const bords = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']
		.map((x) => `<w:${x} w:val="single" w:sz="4" w:space="0" w:color="999999"/>`)
		.join('');
	return `<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>${bords}</w:tblBorders></w:tblPr>${ligne(b.entetes, true)}${b.lignes.map((l) => ligne(l)).join('')}</w:tbl>`;
}

function corps(blocs) {
	return blocs
		.map((b) => {
			if (b.type === 'titre') return para(b.texte, `Titre${b.niveau}`);
			if (b.type === 'paragraphe') return para(b.texte);
			if (b.type === 'note') return para(b.texte, null, { italique: true, taille: 18 });
			if (b.type === 'a_completer') return para(`À compléter : ${b.texte}`, 'ACompleter');
			if (b.type === 'tableau') {
				return (b.titre ? para(b.titre, null, { gras: true }) : '') + tableau(b) + (b.source ? para(`Source : ${b.source}`, null, { italique: true, taille: 16 }) : '');
			}
			return '';
		})
		.join('');
}

const STYLES = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="21"/><w:lang w:val="fr-FR"/></w:rPr></w:rPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:styleId="Titre1"><w:name w:val="heading 1"/><w:pPr><w:spacing w:before="360" w:after="120"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Titre2"><w:name w:val="heading 2"/><w:pPr><w:spacing w:before="240" w:after="80"/><w:outlineLvl w:val="1"/></w:pPr><w:rPr><w:b/><w:sz w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ACompleter"><w:name w:val="A completer"/><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="FFF2CC"/></w:pPr><w:rPr><w:i/></w:rPr></w:style>
</w:styles>`;

/** Document Word à partir des blocs de l'aperçu. */
export function docx(blocs) {
	const document = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>${corps(blocs)}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr></w:body></w:document>`;
	return zip([
		{
			nom: '[Content_Types].xml',
			texte: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>`
		},
		{
			nom: '_rels/.rels',
			texte: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>`
		},
		{
			nom: 'word/_rels/document.xml.rels',
			texte: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>`
		},
		{ nom: 'word/document.xml', texte: document },
		{ nom: 'word/styles.xml', texte: STYLES }
	]);
}

export function enregistrerDocx(nom, blocs) {
	const blob = new Blob([docx(blocs)], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
	const a = document.createElement('a');
	a.href = URL.createObjectURL(blob);
	a.download = `${nom}.docx`;
	a.click();
	setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
