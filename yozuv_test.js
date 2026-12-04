// node yozuv_test.js -- yozuv.js qoidalari bot (services/yozuv.py) bilan bir xilligini tekshiradi
const { lat2cyr } = require('./yozuv.js');
const vec = require('./yozuv_vektorlar.json');
let bad = 0;
for (const [a, b] of vec) {
  const g = lat2cyr(a);
  if (g !== b) { bad++; console.log('FAIL', JSON.stringify(a), '->', JSON.stringify(g), 'kutilgan', JSON.stringify(b)); }
  if (lat2cyr(b) !== b) { bad++; console.log('IDEMPOTENT EMAS', JSON.stringify(b)); }
}
console.log(bad ? `XATO: ${bad}` : `HAMMASI O'TDI (${vec.length} vektor)`);
process.exit(bad ? 1 : 0);
