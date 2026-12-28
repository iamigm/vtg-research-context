#!/usr/bin/env node
// Rebuild the source-only Git ref. No experiment or example code is run.
// Requires a clean checkout of main plus refs/remotes/origin/web-ide.
'use strict'
const fs = require('node:fs')
const cp = require('node:child_process')
const {createHash} = require('node:crypto')
const os = require('node:os')
const path = require('node:path')
const digest = bytes => createHash('sha256').update(bytes).digest('hex')
function check(ok, reason) { if (!ok) throw new Error(reason) }
function git(args, input, env=process.env) {
  return cp.execFileSync('git', args, {input,env,maxBuffer:64*1024*1024,encoding:'utf8'})
}
function oid(...args) {
  const id=git(args).trim()
  check(/^[a-f0-9]{40}$/.test(id),'Expected an object id')
  return id
}
function list(ref) {
  return git(['ls-tree','-rlz',ref]).split('\0').filter(Boolean).map(line=>{
    const tab=line.indexOf('\t')
    const [mode,type,sha,size]=line.slice(0,tab).split(/ +/)
    return {path:line.slice(tab+1),mode,type,sha,size:Number(size)}
  })
}
function loadSource(ref) {
  const tree=list(ref)
  const read=p=>git(['cat-file','blob',ref+':'+p])
  const manifest=JSON.parse(read('EXPERIMENTS.json'))
  const siteText=read('report-site/report-index.json')
  const site=JSON.parse(siteText)
  const resourcesText=read('report-site/archive/resource-index.json')
  const tablesText=read('supplement/server-tables.json')
  const sums=read('supplement/SHA256SUMS')
  check(digest(siteText)===manifest.integrated_backup.report_site.sha256,'Site index checksum')
  check(digest(resourcesText)===site.files.find(f=>f.path==='archive/resource-index.json').sha256,'Link index checksum')
  check(sums.split('\n').includes(digest(tablesText)+'  supplement/server-tables.json'),'CSV index checksum')
  const viewerPath='report-site/dataset_metadata/results/datasets/source_statistics/viewer.html'
  const viewer=tree.some(x=>x.path===viewerPath)?read(viewerPath):null
  return project({tree,manifest,site,resources:JSON.parse(resourcesText),tables:JSON.parse(tablesText),sums,viewer,digest})
}

function project({tree,manifest,site,resources,tables,sums,viewer,digest}) {
  // Input is a single, immutable public backup. Never use a server path for I/O.
  function requireThat(test, why) { if (!test) throw new Error(why) }
  const entries = new Map(tree.map(x=>[x.path,x]))
  const paths = new Map(), folded = new Set(), unavailable = []
  const index = new Map(site.files.map(x=>[x.path,x]))
  const checksums = new Map(sums.trim().split('\n').map(s=>[s.slice(66),s.slice(0,64)]))
  function add(path, from, sum, size, source, text) {
    requireThat(/^(experiments\/|backbones\/manifests\/)/.test(path) &&
      !/[\\\x00-\x1F\x7F]/.test(path) && !path.split('/').some(p=>!p || p.startsWith('.')), 'Invalid source path')
    requireThat(/^[a-f0-9]{64}$/.test(sum), 'Missing checksum: '+path)
    if (paths.has(path)) {
      requireThat(paths.get(path).sum===sum, 'Different bytes for '+path)
      return
    }
    const foldedPath=path.normalize('NFC').toLowerCase()
    requireThat(!folded.has(foldedPath), 'Case conflict: '+path)
    folded.add(foldedPath)
    const item=entries.get(from)
    requireThat(item && item.type==='blob' && ['100644','100755'].includes(item.mode) &&
      /^[0-9a-f]{40}$/.test(item.sha) && item.size===size, 'Bad Git entry: '+from)
    if (text!==undefined) requireThat(digest(text)===sum, 'Reconstruction failed: '+from)
    paths.set(path, {path,from,sha:text===undefined?item.sha:null,mode:item.mode,sum,source,text})
  }
  requireThat(manifest.files.length===manifest.file_count &&
    manifest.files.reduce((n,f)=>n+f.bytes,0)===manifest.total_bytes, 'Partial manifest')
  for (const f of manifest.files) {
    if (f.kind==='experiment_spec'||f.kind==='conversation') continue
    const path=f.path.replace(/^(?:code|evidence|reports)\//,'')
    requireThat(path!==f.path && /^\/home1?\/irteam\//.test(f.source_path) &&
      f.source_path.replace(/^\/home1?\/irteam\//,'')===path, 'Source mismatch: '+f.path)
    add(path,f.path,f.sha256,f.bytes,'manifest')
  }
  const packed=new Map(tables.files.map(x=>[x.path,x]))
  requireThat(packed.size===manifest.compressed_tables.length &&
    packed.size===manifest.integrated_backup.compressed_csv, 'CSV inventory mismatch')
  for (const f of manifest.compressed_tables) {
    const t=packed.get(f.path)
    requireThat(t && t.sha256===f.sha256 && t.bytes===f.bytes && t.archive===f.archive &&
      f.archive==='supplement/server-tables/'+f.path+'.gz' && f.path.endsWith('.csv') &&
      checksums.get(t.archive)===t.gzip_sha256 && !paths.has(f.path),'Bad compressed CSV')
    add(f.path+'.gz',t.archive,t.gzip_sha256,t.gzip_bytes,'csv')
  }
  requireThat(site.documents.length===manifest.integrated_backup.report_site.documents &&
    site.documents.every(d=>paths.get('experiments/'+d.md)?.sum===d.source_sha256 &&
      index.has(d.pdf) && index.has(d.md)), 'Missing report')
  for (const f of site.sources) {
    const path='experiments/'+f.path, out=index.get(f.path)
    if (paths.has(path)) {
      requireThat(paths.get(path).sum===f.sha256,'Original/report conflict: '+path)
    } else if (out && out.sha256===f.sha256) {
      add(path,'report-site/'+f.path,f.sha256,out.bytes,'assets')
    } else if (out && f.path==='dataset_metadata/results/datasets/source_statistics/viewer.html' && viewer) {
      const text=viewer.replace('<script defer src="../../../../archive/links.js"></script>','')
      add(path,'report-site/'+f.path,f.sha256,out.bytes,'recovered',text)
    } else {
      // Never pass off a reduced viewer catalogue as an original source.
      unavailable.push(f.path)
    }
  }
  for (const f of resources.resources) {
    if (f.state!=='stored') continue
    const out=index.get(f.path)
    requireThat(out && out.bytes===f.bytes && out.sha256===f.sha256 &&
      [f.source,f.source+'.txt'].includes(f.path.replace(/^archive\/linked\//,'')) &&
      f.path.startsWith('archive/linked/'), 'Linked resource mismatch: '+f.source)
    add('experiments/'+f.source,'report-site/'+f.path,f.sha256,f.bytes,'linked')
  }
  requireThat(paths.size>0 && paths.size===folded.size,'Empty projection')
  return {files:[...paths.values()].sort((a,b)=>a.path<b.path?-1:a.path>b.path?1:0),unavailable}
}

function build() {
  const head=oid('rev-parse','HEAD')
  const previous=oid('rev-parse','refs/remotes/origin/web-ide')
  const old=list(previous)
  const retired=old.filter(e=>e.path.startsWith('retired/'))
  check(retired.some(e=>e.path==='retired/README.md'),'Retirement ledger missing')
  const {files,unavailable}=loadSource(head)
  const known=new Set(files.map(f=>f.path))
  const missing=old.filter(e=>!e.path.startsWith('retired/')&&!known.has(e.path))
  // An incomplete read, rename, or actual retirement requires positive evidence.
  // The existing review task confirms removals before advancing the ref.
  check(!missing.length,missing.length+' missing paths require a retirement or replacement review')
  check(unavailable.every(p=>p==='artifacts/maintenance/family_catalog.json' ||
    p.endsWith('/web/view_manifest.json')), 'Unexpected transformed resource')
  for (const f of files) {
    const bytes=f.text===undefined?fs.readFileSync(f.from):Buffer.from(f.text)
    check(digest(bytes)===f.sum,'Source checksum: '+f.from)
    if (f.text!==undefined) f.sha=git(['hash-object','-w','--stdin'],bytes).trim()
  }
  const all=[...files,...retired]
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'vtg-tree-'))
  let root
  try {
    const env={...process.env,GIT_INDEX_FILE:path.join(tmp,'index')}
    git(['read-tree','--empty'],undefined,env)
    git(['update-index','-z','--index-info'],all.map(f=>f.mode+' '+f.sha+'\t'+f.path+'\0').join(''),env)
    root=git(['write-tree'],undefined,env).trim()
    const plan=new Map(all.map(f=>[f.path,f.mode+' '+f.sha]))
    const built=list(root)
    check(built.length===all.length && built.every(f=>plan.get(f.path)===f.mode+' '+f.sha),'Tree verification')
  } finally {
    fs.rmSync(tmp,{recursive:true,force:true})
  }
  console.log('Verified',files.length,'IDE paths and',retired.length,'archive files. Excluded generated manifests:',unavailable.length)
  if (root===oid('rev-parse',previous+'^{tree}')) return
  // Never replace a manual edit or rebuild over a changed source.
  const src=git(['show','-s','--format=%B',previous]).match(/^Source-main: ([a-f0-9]{40})$/m)
  check(src,'Unrecognized mirror commit')
  check(git(['ls-remote','origin','refs/heads/main']).split('\t')[0]===head,'Stale source')
  const rev=oid('commit-tree',root,'-p',previous,'-m','Sync verified web IDE paths','-m','Source-main: '+head)
  git(['push','origin',rev+':refs/heads/web-ide'])
}
if (require.main===module) build()
module.exports={project,loadSource}
