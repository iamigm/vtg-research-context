import hashlib
import json
import pathlib
import zipfile
import xml.etree.ElementTree as ET

base = pathlib.Path(__file__).resolve().parents[2]
file = base / 'outputs/catalogue/VTG_MR_HD_2026.xlsx'
source = json.loads((base / 'research_2026_update/catalogue.json').read_text())
namespace = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
result = {'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(), 'source_records': len(source['records']), 'sheets': [], 'tables': []}
identifiers = []
expected_counts = [126, 120, 19, 13]
with zipfile.ZipFile(file) as archive:
    workbook = ET.fromstring(archive.read('xl/workbook.xml'))
    names = [x.attrib['name'] for x in workbook.findall('s:sheets/s:sheet', namespace)]
    assert names == ['조사 요약', '직접 관련', '인접 참고', '별도 트랙', '보류 후보', '조사 범위']
    for i, name in enumerate(names):
        sheet = ET.fromstring(archive.read(f'xl/worksheets/sheet{i + 1}.xml'))
        pane = sheet.find('s:sheetViews/s:sheetView/s:pane', namespace)
        result['sheets'].append({'name': name, 'pane': pane.attrib if pane is not None else None})
        if i in range(1, 5):
            cells = sheet.findall('s:sheetData/s:row/s:c', namespace)
            ids = [cell.find('s:v', namespace).text for cell in cells if cell.attrib['r'].startswith('A') and cell.attrib['r'] != 'A1' and cell.find('s:v', namespace) is not None]
            assert len(ids) == expected_counts[i - 1], (name, len(ids))
            identifiers.extend(ids)
            assert pane.attrib['xSplit'] == '3' and pane.attrib['ySplit'] == '1'
        if i == 5:
            assert pane.attrib['xSplit'] == '1' and pane.attrib['ySplit'] == '1'
    for member in archive.namelist():
        if member.startswith('xl/tables/table') and member.endswith('.xml'):
            table = ET.fromstring(archive.read(member))
            assert table.find('s:autoFilter', namespace) is not None
            result['tables'].append({'name': table.attrib.get('name'), 'ref': table.attrib.get('ref')})
assert len(result['tables']) == 5
assert set(identifiers) == {str(r['id']) for r in source['records']}
assert len(identifiers) == len(source['records'])
assert not pathlib.Path(str(file) + '.inspect.ndjson').exists()
result['all_record_ids_preserved'] = True
result['sidecar_outside_outputs'] = True
(base / 'research_2026_update/workbook_qa/native_structure.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
print(json.dumps(result, ensure_ascii=False, indent=2))
