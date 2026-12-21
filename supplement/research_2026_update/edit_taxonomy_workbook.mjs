import { fileURLToPath as vtgWorkspaceURL } from 'node:url';
import fs from 'node:fs/promises';
import path from 'node:path';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';

const root=vtgWorkspaceURL(new URL('../', import.meta.url));
const outputDir=path.join(root,'outputs/catalogue');
const input=path.join(outputDir,'VTG_MR_HD_2026.xlsx');
const qa=path.join(root,'research_2026_update/taxonomy/qa');
await fs.mkdir(qa,{recursive:true});
const sourcePath=process.argv.includes('--edit')?path.join(qa,'before.xlsx'):input;
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(sourcePath));
if(process.argv.includes('--help-table')){
  console.log(wb.help('table',{search:'resize|columns|add',include:'index,notes,examples',maxChars:5000}).ndjson);
} else if(process.argv.includes('--inspect')){
  console.log((await wb.inspect({kind:'workbook,sheet,table',maxChars:5500,tableMaxRows:2,tableMaxCols:4})).ndjson);
  console.log(wb.help('range.insert',{include:'index,notes,examples',maxChars:4000}).ndjson);
  const blob=await wb.render({sheetName:'직접 관련',range:'A1:E4',scale:1.2,format:'png'});
  await fs.writeFile(path.join(qa,'before.png'),new Uint8Array(await blob.arrayBuffer()));
  await fs.copyFile(input,path.join(qa,'before.xlsx'));
} else {
  const classifications=JSON.parse(await fs.readFile(path.join(root,'research_2026_update/taxonomy/classifications.json'),'utf8'));
  const byId=new Map(classifications.map(r=>[r.id,r]));
  if(byId.size!==278)throw new Error('Expected all 278 classifications');
  const specs=[['직접 관련',126,'DirectPapers'],['인접 참고',120,'AdjacentPapers'],['별도 트랙',19,'SupplementPapers'],['보류 후보',13,'PendingPapers']];
  const unchanged=['조사 요약','조사 범위'].map(name=>{
    const s=wb.worksheets.getItem(name);return {name,values:s.getUsedRange().values,formulas:s.getUsedRange().formulas};
  });
  const original=[];
  const seen=new Set();
  const visualLength=s=>[...String(s)].reduce((n,c)=>n+(/[^\x00-\x7F]/.test(c)?1.8:1),0);
  const lines=(s,w)=>String(s).split('\n').reduce((n,l)=>n+Math.max(1,Math.ceil(visualLength(l)/(w-3))),0);
  for(const [name,count,tableName] of specs){
    const s=wb.worksheets.getItem(name), n=count+1;
    const old=s.getRange(`A1:X${n}`).values;
    if(old[0].includes('Training Paradigm'))throw new Error('Input already classified');
    const oldFormulas=s.getRange(`A1:X${n}`).formulas;
    original.push({name,values:old,formulas:oldFormulas});
    const widths=Array.from({length:24},(_,j)=>s.getRangeByIndexes(0,j,n,1).format.columnWidth);
    const oldTable=s.tables.getItem(tableName);
    const oldStyle=oldTable.style;
    oldTable.delete();
    // Shift the existing descriptive/source columns right without touching ID/Venue/title.
    for(let j=23;j>=3;j--){
      s.getRangeByIndexes(0,j+2,n,1).copyFrom(s.getRangeByIndexes(0,j,n,1),'all');
      s.getRangeByIndexes(0,j+2,n,1).format.columnWidth=widths[j];
    }
    s.getRange(`D1:E${n}`).copyFrom(s.getRange(`F1:G${n}`),'all');
    s.getRange(`D1:D${n}`).format.columnWidth=54;
    s.getRange(`E1:E${n}`).format.columnWidth=56;
    const vals=old.slice(1).map(row=>{
      const r=byId.get(row[0]);if(!r||r.title!==row[2])throw new Error(`ID/title mismatch ${row[0]}`);
      seen.add(r.id);return [r.training_paradigm,r.methodological_taxonomy];
    });
    s.getRange('D1:E1').values=[['Training Paradigm','Methodological Taxonomy']];
    s.getRange(`D2:E${n}`).values=vals;
    s.getRange(`D2:E${n}`).setNumberFormat('@');
    s.getRange(`D2:E${n}`).format.wrapText=true;
    s.getRange(`D2:E${n}`).format.verticalAlignment='top';
    const table=s.tables.add(`A1:Z${n}`,true,tableName);
    if(oldStyle)table.style=oldStyle;
    table.showFilterButton=true;
    table.showTotals=false;
    for(let r=2;r<=n;r++){
      const classification=byId.get(old[r-1][0]);
      const rr=s.getRange(`A${r}:Z${r}`);
      const height=Math.max(rr.format.rowHeight||54, Math.max(lines(vals[r-2][0],54),lines(vals[r-2][1],56))*13+12);
      rr.format.rowHeight=Math.min(350,height);
      const note=[`분류 확인일: 2026-11-03`, `검토 수준: ${classification.evidence_level}`, classification.review_scope||'학습·방법 관련 공개 내용 확인. 전체 원문 통독을 의미하지 않음.', `Training 근거: ${classification.training_basis}`, `Method 근거: ${classification.method_basis}`,classification.unresolved?`미확인·해석 범위: ${classification.unresolved}`:'',`출처:\n${classification.source_urls.join('\n')}`].filter(Boolean).join('\n\n');
      wb.notes.add({id:`${name}:D${r}`,target:{cell:{sheetName:name,sheetId:s.sheetId,address:`D${r}`}},authorId:'',createdAt:'',body:{plainText:note}});
    }
    const current=s.getRange(`A1:Z${n}`).values;
    const restored=current.map(row=>[...row.slice(0,3),...row.slice(5)]);
    if(JSON.stringify(restored)!==JSON.stringify(old))throw new Error(`Original values changed: ${name}`);
  }
  if(seen.size!==278)throw new Error('Classification coverage incomplete');
  for(const {name,values,formulas} of unchanged){
    const s=wb.worksheets.getItem(name);
    if(JSON.stringify(s.getUsedRange().values)!==JSON.stringify(values)||JSON.stringify(s.getUsedRange().formulas)!==JSON.stringify(formulas))throw new Error(`Unrelated sheet changed: ${name}`);
  }
  wb.recalculate();
  const totals=wb.worksheets.getItem('조사 요약').getRange('C7:G7').values[0];
  if(JSON.stringify(totals)!=='[126,120,19,13,278]')throw new Error('Summary totals changed');
  const inspection=[];
  for(const [name] of specs)inspection.push((await wb.inspect({kind:'table',range:`${name}!A1:E3`,tableMaxRows:3,tableMaxCols:5,maxChars:2400})).ndjson);
  const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},maxChars:2000});
  inspection.push(errors.ndjson);
  await fs.writeFile(path.join(qa,'inspection.ndjson'),inspection.join('\n'));
  for(const [name] of specs){
    const blob=await wb.render({sheetName:name,range:'C1:E5',scale:1.3,format:'png'});
    await fs.writeFile(path.join(qa,`${name}.png`),new Uint8Array(await blob.arrayBuffer()));
  }
  await fs.writeFile(path.join(qa,'baseline_values.json'),JSON.stringify({original,unchanged}));
  const xlsx=await SpreadsheetFile.exportXlsx(wb);await xlsx.save(input);
  try{await fs.rename(`${input}.inspect.ndjson`,path.join(qa,'export_inspection.ndjson'));}catch(e){if(e.code!=='ENOENT')throw e;}
  await fs.writeFile(path.join(qa,'verification.json'),JSON.stringify({rows:seen.size,totals,originalValuesPreserved:true,unrelatedSheetsPreserved:true,errors:errors.ndjson,columns:['D: Training Paradigm','E: Methodological Taxonomy'],output:input},null,2));
  console.log(JSON.stringify({rows:seen.size,totals,output:input,errors:errors.ndjson}));
}
