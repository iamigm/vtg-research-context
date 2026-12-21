import { fileURLToPath as vtgWorkspaceURL } from 'node:url';
import fs from 'node:fs/promises';
import path from 'node:path';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const workspace = vtgWorkspaceURL(new URL('../', import.meta.url));
const sourcePath = path.join(workspace, 'research_2026_update/catalogue.json');
const outputDir = path.join(workspace, 'outputs/catalogue');
const qaDir = path.join(workspace, 'research_2026_update/workbook_qa');
const outputPath = path.join(outputDir, 'VTG_MR_HD_2026.xlsx');
const source = JSON.parse(await fs.readFile(sourcePath, 'utf8'));
const records = source.records;
if (!Array.isArray(records) || !records.length) throw new Error('Catalogue records are missing.');
const allowedListings = new Set(['direct', 'adjacent', 'supplement', 'pending']);
if (records.some(r => !allowedListings.has(r.listing))) throw new Error('Unexpected listing category.');
const ids = records.map(r => String(r.id));
if (new Set(ids).size !== ids.length) throw new Error('Catalogue IDs are not unique.');

const asText = value => {
  if (value == null) return '';
  if (Array.isArray(value)) return value.map(asText).filter(Boolean).join('\n');
  if (typeof value === 'object') return Object.entries(value).map(([k, v]) => `${k}: ${asText(v)}`).join('\n');
  return String(value);
};
const asNumber = value => value == null || value === '' ? null : Number.isFinite(Number(value)) ? Number(value) : null;
const asDate = value => {
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return null;
  const date = new Date(`${value}T00:00:00Z`);
  return Number.isNaN(date.getTime()) ? null : date;
};
const col = zeroIndex => {
  let n = zeroIndex + 1, result = '';
  while (n) { n--; result = String.fromCharCode(65 + n % 26) + result; n = Math.floor(n / 26); }
  return result;
};
const visualLength = text => [...String(text)].reduce((n, ch) => n + (/[^\x00-\x7F]/.test(ch) ? 1.8 : 1), 0);
const estimatedLines = (value, width) => {
  if (value == null) return 1;
  return String(value).split('\n').reduce((n, line) => n + Math.max(1, Math.ceil(visualLength(line) / Math.max(8, width - 2))), 0);
};
const font = 'Arial';
const colors = { ink: '#202C3C', navy: '#233D5B', blue: '#355F88', pale: '#F1F5F9', amber: '#9A6B2D', line: '#D3DCE6', link: '#245E99' };
const specs = [
  ['direct', '직접 관련', 'DirectPapers', colors.blue],
  ['adjacent', '인접 참고', 'AdjacentPapers', '#637A91'],
  ['supplement', '별도 트랙', 'SupplementPapers', colors.amber],
  ['pending', '보류 후보', 'PendingPapers', '#8B929B'],
];
const columns = [
  ['ID', 'id', 10], ['Venue', 'venue', 17], ['논문 제목', 'title', 65],
  ['핵심 내용', 'summary_ko', 55], ['참고할 이유', 'why_ko', 49],
  ['과제', 'task', 27], ['트랙', 'track', 20], ['공개·채택 상태', 'status', 34],
  ['관련도', 'relation_ko', 13], ['제목 키워드', 'title_keywords', 16],
  ['행사·기준 연도', 'year', 12], ['출판 연도', 'publication_year', 12],
  ['최초 온라인 공개일', 'first_online_date', 17], ['저자', 'authors', 42],
  ['데이터·벤치마크', 'datasets', 38], ['공식 페이지', 'official_url', 68],
  ['원문', 'paper_url', 68], ['코드', 'code_url', 58], ['DOI', 'doi', 32],
  ['검토 범위', 'review_level', 25], ['검증 내용', 'verification', 76],
  ['검증 출처', 'source_urls', 90], ['확인일', 'checked_at', 14], ['Venue 구분', 'venue_group', 24],
];
const wb = Workbook.create();
const summary = wb.worksheets.add('조사 요약');
const sheets = new Map(specs.map(([key, name]) => [key, wb.worksheets.add(name)]));
const coverageSheet = wb.worksheets.add('조사 범위');
const rowCounts = {};

function styleBase(sheet, rows, cols) {
  sheet.showGridLines = false;
  sheet.getRangeByIndexes(0, 0, rows, cols).format.font = { name: font, size: 10, color: colors.ink };
  sheet.getRangeByIndexes(0, 0, rows, cols).format.verticalAlignment = 'center';
}
function styleHeaders(sheet, endColumn, fill = colors.navy) {
  const header = sheet.getRange(`A1:${endColumn}1`);
  header.format.fill = fill;
  header.format.font = { name: font, size: 10, bold: true, color: '#FFFFFF' };
  header.format.horizontalAlignment = 'center';
  header.format.verticalAlignment = 'center';
  header.format.wrapText = true;
  header.format.rowHeight = 34;
  header.format.borders = { insideVertical: { style: 'thin', color: '#FFFFFF' } };
}
function rowHeight(values, definitions, minimum = 56) {
  return Math.min(400, Math.max(minimum, ...values.map((v, i) => estimatedLines(v, definitions[i][2]) * 13 + 12)));
}
function paperRowHeight(values) {
  return Math.max(54, ...[2, 3, 4, 5, 6, 7].map(i => estimatedLines(values[i], columns[i][2]) * 13 + 12));
}

for (const [key, name, tableName, tabColor] of specs) {
  const sheet = sheets.get(key);
  const selected = records.filter(r => r.listing === key);
  rowCounts[key] = selected.length;
  const matrix = selected.map(r => columns.map(([, field]) => {
    if (field === 'year' || field === 'publication_year') return asNumber(r[field]);
    if (field === 'first_online_date') return asDate(r[field]) || asText(r[field]);
    if (field === 'checked_at') return asDate(r[field]) || asText(r[field]);
    if (field === 'title_keywords' && typeof r[field] === 'boolean') return r[field] ? '포함' : '미포함';
    return asText(r[field]);
  }));
  const last = Math.max(2, matrix.length + 1);
  const end = col(columns.length - 1);
  styleBase(sheet, last, columns.length);
  sheet.getRange(`A1:${end}1`).values = [columns.map(([header]) => header)];
  if (matrix.length) sheet.getRange(`A2:${end}${matrix.length + 1}`).values = matrix;
  columns.forEach(([, , width], i) => sheet.getRange(`${col(i)}1:${col(i)}${last}`).format.columnWidth = width);
  sheet.getRange(`A2:${end}${last}`).format.wrapText = true;
  sheet.getRange(`A2:${end}${last}`).format.verticalAlignment = 'top';
  if (matrix.length) {
    matrix.forEach((values, i) => {
      const range = sheet.getRange(`A${i + 2}:${end}${i + 2}`);
      range.format.rowHeight = paperRowHeight(values);
      if (i % 2 === 1) range.format.fill = '#F4F7FA';
    });
  }
  sheet.getRange(`K2:L${last}`).setNumberFormat('0');
  sheet.getRange(`K2:L${last}`).format.horizontalAlignment = 'right';
  sheet.getRange(`M2:M${last}`).setNumberFormat('yyyy-mm-dd');
  sheet.getRange(`W2:W${last}`).setNumberFormat('yyyy-mm-dd');
  sheet.getRange(`P2:S${last}`).format.font = { name: font, size: 10, color: colors.link };
  sheet.getRange(`V2:V${last}`).format.font = { name: font, size: 10, color: colors.link };
  const table = sheet.tables.add(`A1:${end}${matrix.length + 1}`, true, tableName);
  table.showFilterButton = true;
  table.showTotals = false;
  sheet.getRange(`A2:${end}${last}`).format.fill = '#FFFFFF';
  sheet.getRange(`A2:${end}${last}`).format.font = { name: font, size: 10, color: colors.ink };
  sheet.getRange(`A2:${end}${last}`).format.horizontalAlignment = 'left';
  matrix.forEach((values, i) => {
    if (i % 2 === 1) sheet.getRange(`A${i + 2}:${end}${i + 2}`).format.fill = '#F4F7FA';
  });
  sheet.getRange(`P2:S${last}`).format.font = { name: font, size: 10, color: colors.link };
  sheet.getRange(`V2:V${last}`).format.font = { name: font, size: 10, color: colors.link };
  sheet.getRange(`N2:X${last}`).format.wrapText = false;
  sheet.getRange(`K2:M${last}`).format.horizontalAlignment = 'right';
  sheet.getRange(`W2:W${last}`).format.horizontalAlignment = 'right';
  styleHeaders(sheet, end);
  sheet.freezePanes.freezeRows(1);
  sheet.freezePanes.freezeColumns(3);
  sheet.tabColor = tabColor;
}

const coverageColumns = [['Venue', 'venue', 25], ['범위', 'scope', 38], ['조사 방법', 'method', 88], ['공식 출처', 'source', 95], ['한계·주의점', 'limitations', 105]];
const coverage = Array.isArray(source.coverage) ? source.coverage : [];
styleBase(coverageSheet, Math.max(2, coverage.length + 1), coverageColumns.length);
coverageSheet.getRange('A1:E1').values = [coverageColumns.map(([header]) => header)];
if (coverage.length) coverageSheet.getRange(`A2:E${coverage.length + 1}`).values = coverage.map(r => coverageColumns.map(([, field]) => asText(r[field])));
coverageColumns.forEach(([, , width], i) => coverageSheet.getRange(`${col(i)}1:${col(i)}${Math.max(2, coverage.length + 1)}`).format.columnWidth = width);
coverageSheet.getRange(`A2:E${Math.max(2, coverage.length + 1)}`).format.wrapText = true;
coverageSheet.getRange(`A2:E${Math.max(2, coverage.length + 1)}`).format.verticalAlignment = 'top';
coverage.forEach((r, i) => {
  const values = coverageColumns.map(([, field]) => asText(r[field]));
  const range = coverageSheet.getRange(`A${i + 2}:E${i + 2}`);
  range.format.rowHeight = rowHeight(values, coverageColumns, 80);
  if (i % 2 === 1) range.format.fill = '#F4F7FA';
});
coverageSheet.getRange(`D2:D${Math.max(2, coverage.length + 1)}`).format.font = { name: font, size: 10, color: colors.link };
const coverageTable = coverageSheet.tables.add(`A1:E${coverage.length + 1}`, true, 'CoverageTable');
coverageTable.showFilterButton = true;
coverageSheet.getRange(`A2:E${Math.max(2, coverage.length + 1)}`).format.fill = '#FFFFFF';
coverageSheet.getRange(`A2:E${Math.max(2, coverage.length + 1)}`).format.font = { name: font, size: 10, color: colors.ink };
coverageSheet.getRange(`A2:E${Math.max(2, coverage.length + 1)}`).format.horizontalAlignment = 'left';
coverage.forEach((r, i) => { if (i % 2 === 1) coverageSheet.getRange(`A${i + 2}:E${i + 2}`).format.fill = '#F4F7FA'; });
coverageSheet.getRange(`D2:D${Math.max(2, coverage.length + 1)}`).format.font = { name: font, size: 10, color: colors.link };
styleHeaders(coverageSheet, 'E');
coverageSheet.freezePanes.freezeRows(1);
coverageSheet.freezePanes.freezeColumns(1);
coverageSheet.tabColor = '#7D8793';

const venues = [...new Set(records.map(r => asText(r.venue)))].sort((a, b) => {
  const first = ['CVPR', 'ECCV', 'NeurIPS', 'ICML', 'AAAI', 'ICLR'];
  const ai = first.indexOf(a), bi = first.indexOf(b);
  if (ai >= 0 || bi >= 0) return (ai >= 0 ? ai : 100) - (bi >= 0 ? bi : 100);
  return a.localeCompare(b, 'en');
});
const firstVenueRow = 8;
const finalVenueRow = firstVenueRow + venues.length - 1;
styleBase(summary, Math.max(20, finalVenueRow), 10);
summary.tabColor = colors.navy;
summary.getRange(`A1:A${Math.max(20, finalVenueRow)}`).format.columnWidth = 35;
summary.getRange(`B1:B${Math.max(20, finalVenueRow)}`).format.columnWidth = 20;
summary.getRange(`C1:F${Math.max(20, finalVenueRow)}`).format.columnWidth = 14;
summary.getRange(`G1:G${Math.max(20, finalVenueRow)}`).format.columnWidth = 12;
summary.getRange(`H1:H${Math.max(20, finalVenueRow)}`).format.columnWidth = 4;
summary.getRange(`I1:I${Math.max(20, finalVenueRow)}`).format.columnWidth = 18;
summary.getRange(`J1:J${Math.max(20, finalVenueRow)}`).format.columnWidth = 80;
summary.getRange('A2').values = [['2026 영상 구간 검색·하이라이트 논문 조사']];
summary.getRange('A2:F2').format.font = { name: font, size: 15, color: colors.navy, bold: true };
summary.getRange('A2:F2').format.rowHeight = 30;
summary.getRange('A3:F3').format.borders = { bottom: { style: 'thin', color: colors.line } };
summary.getRange('A4:B4').values = [['조사 기준일', new Date('2026-10-29T00:00:00Z')]];
summary.getRange('B4').setNumberFormat('yyyy-mm-dd');
summary.getRange('D4:E4').values = [['기준 연도', 2026]];
summary.getRange('E4').setNumberFormat('0');
summary.getRange('A6:G6').values = [['Venue', 'Venue 구분', '직접 관련', '인접 참고', '별도 트랙', '보류 후보', '전체']];
summary.getRange('A6:G6').format.fill = colors.navy;
summary.getRange('A6:G6').format.font = { name: font, size: 10, bold: true, color: '#FFFFFF' };
summary.getRange('A6:G6').format.horizontalAlignment = 'center';
summary.getRange('A6:G6').format.rowHeight = 30;
summary.getRange('A6:G6').format.borders = { insideVertical: { style: 'thin', color: '#FFFFFF' } };
summary.getRange('A7:B7').values = [['전체', '보류 후보 포함']];
summary.getRange(`A${firstVenueRow}:B${finalVenueRow}`).values = venues.map(v => [v, [...new Set(records.filter(r => r.venue === v).map(r => asText(r.venue_group)))].join('\n')]);
summary.getRange(`A${firstVenueRow}:B${finalVenueRow}`).format.wrapText = true;
const formulas = venues.map((v, i) => {
  const r = firstVenueRow + i;
  return [...specs.map(([key, name]) => `=COUNTIFS('${name}'!$B$2:$B$${Math.max(2, rowCounts[key] + 1)},$A${r})`), `=SUM(C${r}:F${r})`];
});
summary.getRange(`C${firstVenueRow}:G${finalVenueRow}`).formulas = formulas;
summary.getRange('C7:G7').formulas = [[...['C', 'D', 'E', 'F'].map(c => `=SUM(${c}${firstVenueRow}:${c}${finalVenueRow})`), '=SUM(C7:F7)']];
summary.getRange(`C7:G${finalVenueRow}`).setNumberFormat('#,##0');
summary.getRange(`C7:G${finalVenueRow}`).format.horizontalAlignment = 'right';
summary.getRange(`A7:G${finalVenueRow}`).format.rowHeight = 30;
summary.getRange('A7:G7').format.fill = '#E8EEF5';
summary.getRange('A7:G7').format.font = { name: font, size: 10, color: colors.navy, bold: true };
summary.getRange('A7:G7').format.borders = { bottom: { style: 'thin', color: colors.line } };
venues.forEach((v, i) => {
  const row = firstVenueRow + i;
  summary.getRange(`A${row}:G${row}`).format.rowHeight = Math.max(30, estimatedLines(v, 35) * 13 + 10);
  if (i % 2) summary.getRange(`A${row}:G${row}`).format.fill = '#F6F8FB';
});
summary.getRange('I6:J6').values = [['구분', '포함 기준']];
summary.getRange('I6:J6').format.font = { name: font, size: 10, bold: true, color: colors.navy };
summary.getRange('I6:J6').format.borders = { bottom: { style: 'thin', color: colors.line } };
summary.getRange('I7:J10').values = [
  ['직접 관련', 'VTG·MR·HD와 자연어 기반 시간 구간 검색이 핵심 기여인 논문'],
  ['인접 참고', '시간 근거·프레임 선택·공간 조건·요약 등 전이 지점이 있는 선별 논문'],
  ['별도 트랙', 'Findings·워크숍·데모 등 핵심 본회의 집계와 구분할 항목'],
  ['보류 후보', '연도·채택·출판 상태의 확인이 더 필요한 후보'],
];
summary.getRange('I12:J16').values = [
  ['연도', '학회 행사 연도와 학술지 출판·최초 온라인 연도를 구분해 표시'],
  ['범위', '2026-10-29까지 공개된 공식 자료. 학회별 검색 범위와 한계는 조사 범위에 기록'],
  ['검토 수준', '공식 목록·초록 중심 조사. 각 행에 실제 검토 범위와 근거를 기록'],
  ['집계', '중복을 제거한 논문 단위. 수식은 각 목록의 Venue 열을 직접 참조'],
  ['제목 키워드', '정확한 키워드가 없어도 같은 과제를 다루는 논문은 직접 관련에 포함'],
];
summary.getRange('I7:J16').format.wrapText = true;
summary.getRange('I7:J16').format.verticalAlignment = 'top';
summary.getRange('I7:I16').format.font = { name: font, size: 10, bold: true, color: colors.navy };
for (const r of [7, 8, 9, 10, 12, 13, 14, 15, 16]) summary.getRange(`A${r}:J${r}`).format.rowHeight = 34;

await fs.mkdir(qaDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });
wb.recalculate();
const totals = summary.getRange('C7:G7').values[0];
const expected = [...specs.map(([key]) => rowCounts[key]), records.length];
if (totals.some((v, i) => v !== expected[i])) throw new Error(`Summary mismatch: ${JSON.stringify({totals, expected})}`);

// One reversible input edit verifies that the COUNTIFS summary is live.
const firstDirect = records.find(r => r.listing === 'direct');
if (firstDirect) {
  const venueRow = firstVenueRow + venues.indexOf(asText(firstDirect.venue));
  const cell = summary.getRange(`C${venueRow}`);
  const before = cell.values[0][0];
  const inputCell = sheets.get('direct').getRange('B2');
  const original = inputCell.values[0][0];
  inputCell.values = [['QA_TEMP_VENUE']];
  wb.recalculate();
  const changed = cell.values[0][0];
  inputCell.values = [[original]];
  wb.recalculate();
  if (changed !== before - 1 || cell.values[0][0] !== before) throw new Error('Live COUNTIFS recalculation failed.');
}

const inspection = [];
inspection.push((await wb.inspect({kind: 'table', range: '조사 요약!A6:G16', include: 'values,formulas', tableMaxRows: 11, tableMaxCols: 7, maxChars: 8500})).ndjson);
for (const [, name] of specs) inspection.push((await wb.inspect({kind: 'table', range: `${name}!A1:E3`, include: 'values,formulas', tableMaxRows: 3, tableMaxCols: 5, tableMaxCellChars: 90, maxChars: 3000})).ndjson);
inspection.push((await wb.inspect({kind: 'table', range: '조사 범위!A1:E3', include: 'values,formulas', tableMaxRows: 3, tableMaxCols: 5, tableMaxCellChars: 100, maxChars: 3500})).ndjson);
const errors = await wb.inspect({kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options: {useRegex: true, maxResults: 30}, summary: 'final formula error scan', maxChars: 4000});
inspection.push(errors.ndjson);
await fs.writeFile(path.join(qaDir, 'inspection.ndjson'), inspection.join('\n'));

const previews = [['조사 요약', 'A1:G16', 'summary'], ...specs.map(([key, name]) => [name, `A1:E${Math.min(4, Math.max(2, rowCounts[key] + 1))}`, key]), ['조사 범위', 'A1:C3', 'coverage']];
for (const [sheetName, range, file] of previews) {
  const previewSheet = wb.worksheets.getItem(sheetName);
  if (sheetName !== '조사 요약') previewSheet.freezePanes.unfreeze();
  const blob = await wb.render({sheetName, range, scale: 1.4, format: 'png'});
  await fs.writeFile(path.join(qaDir, `${file}.png`), new Uint8Array(await blob.arrayBuffer()));
  if (sheetName !== '조사 요약') {
    previewSheet.freezePanes.freezeRows(1);
    previewSheet.freezePanes.freezeColumns(sheetName === '조사 범위' ? 1 : 3);
  }
}
wb.recalculate();
const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
try {
  await fs.rename(`${outputPath}.inspect.ndjson`, path.join(qaDir, 'export_inspection.ndjson'));
} catch (error) {
  if (error.code !== 'ENOENT') throw error;
}
await fs.writeFile(path.join(qaDir, 'verification.json'), JSON.stringify({outputPath, records: records.length, counts: rowCounts, summaryValues: totals, liveRecalculation: true, renderedSheets: previews.map(([name]) => name), errors: errors.ndjson, sourcePath}, null, 2));
console.log(JSON.stringify({outputPath, records: records.length, counts: rowCounts, summaryValues: totals, renderedSheets: previews.length, formulaErrorScan: errors.ndjson}));
