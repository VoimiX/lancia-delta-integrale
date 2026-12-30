const fs=require('fs'), path=require('path')
const modules=path.resolve(__dirname,'node_modules')
const build=require(path.join(modules,'esbuild'))
process.chdir(__dirname)
const name='Delta-Integrale-Martini'
const input=process.argv.includes('--rebuilt')?'../build':'../model'
const output='../build'
fs.mkdirSync(output,{recursive:true})
const license=fs.readFileSync(path.join(modules,'three/LICENSE'),'utf8')
const script=build.buildSync({
  entryPoints:['view.js'],absWorkingDir:__dirname,bundle:true,write:false,
  target:'es2020',minify:true,nodePaths:[modules],legalComments:'none'
}).outputFiles[0].text
const asset=fs.readFileSync(path.join(input,name+'.glb'))
if(asset.toString('ascii',0,4)!=='glTF'||asset.readUInt32LE(8)!==asset.length)throw Error('Missing or damaged GLB')
const template=fs.readFileSync('index.html','utf8')
if(!template.includes('__DATA__')||!template.includes('__CODE__')) throw Error('Broken template')
const html=template.replace('__CODE__',()=> '/* Three.js\n'+license+'*/\n'+script.replace(/<\/script/gi,'<\\/script')).replace('__DATA__',()=>asset.toString('base64'))
fs.writeFileSync(path.join(output,name+'.html'),html.replace(/\r?\n/g,'\r\n'))
console.log('Packed',asset.length,'bytes of GLB in a standalone viewer')
