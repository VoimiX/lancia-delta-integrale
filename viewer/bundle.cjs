const fs=require('fs'), path=require('path')
const modules=path.resolve(__dirname,'node_modules')
const build=require(path.join(modules,'esbuild'))
process.chdir(__dirname)
const name='Delta-Integrale-Martini'
const input=process.argv.includes('--rebuilt')?'../build':'../model'
const pages=process.argv.includes('--pages')
const output=pages?'../build/pages':'../build'
fs.mkdirSync(output,{recursive:true})
const license=fs.readFileSync(path.join(modules,'three/LICENSE'),'utf8')
const script=build.buildSync({
  entryPoints:['view.js'],absWorkingDir:__dirname,bundle:true,write:false,
  define:{__PAGES__:JSON.stringify(pages)},
  target:'es2020',minify:true,nodePaths:[modules],legalComments:'none'
}).outputFiles[0].text
const asset=fs.readFileSync(path.join(input,name+'.glb'))
if(asset.toString('ascii',0,4)!=='glTF'||asset.readUInt32LE(8)!==asset.length)throw Error('Missing or damaged GLB')
let template=fs.readFileSync('index.html','utf8')
if(!template.includes('__DATA__')||!template.includes('__CODE__')) throw Error('Broken template')
let payload
if(pages){
  // Serve binary data separately. Keep the uncompressed GLB for older browsers.
  const compressed=require('node:zlib').gzipSync(asset)
  const version=require('node:crypto').createHash('sha256').update(asset).digest('hex').slice(0,12)
  const file=name+'.glb'
  fs.writeFileSync(path.join(output,file),asset)
  fs.writeFileSync(path.join(output,file+'.gz'),compressed)
  payload=JSON.stringify({file,version,size:asset.length,gzipSize:compressed.length})
  template=template.replace('</style>',()=>fs.readFileSync('pages.css','utf8')+'\n</style>')
    .replace('type="application/octet-stream"','type="application/json"')
    .replace('</head>','<link rel="icon" href="data:,">\n</head>')
}else{
  payload=asset.toString('base64')
}
const html=template.replace('__CODE__',()=> '/* Three.js\n'+license+'*/\n'+script.replace(/<\/script/gi,'<\\/script')).replace('__DATA__',()=>payload)
const filename=path.join(output,pages?'index.html':name+'.html')
fs.writeFileSync(filename,html.replace(/\r?\n/g,'\r\n'))
console.log('Built',filename,'with',asset.length,'bytes of GLB')
