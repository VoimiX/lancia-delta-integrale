import {FileLoader} from 'three'

export async function loadOnline({file,version,size,gzipSize}){
  const packed=typeof DecompressionStream==='function'
  const url=file+(packed?'.gz':'')+'?v='+version
  const status=document.getElementById('status')
  const label=document.createElement('span')
  const bar=document.createElement('progress')
  bar.setAttribute('aria-label','Loading the 3D model')
  bar.max=packed?gzipSize:size
  bar.value=0
  label.textContent='Loading model…'
  status.replaceChildren(label,bar)
  const loader=new FileLoader().setResponseType('arraybuffer')
  let buffer=await loader.loadAsync(url,({loaded})=>{
    bar.value=Math.min(loaded,bar.max)
    label.textContent='Loading model · '+Math.floor(bar.position*100)+'%'
  })
  bar.value=bar.max
  label.textContent='Preparing the car…'
  // Some hosts already decode .gz files via the Content-Encoding header.
  if(packed && new Uint8Array(buffer)[0]===0x1f){
    const stream=new Blob([buffer]).stream().pipeThrough(new DecompressionStream('gzip'))
    buffer=await new Response(stream).arrayBuffer()
  }
  const header=new DataView(buffer)
  if(buffer.byteLength!==size || header.getUint32(0,true)!==0x46546c67 || header.getUint32(8,true)!==size){
    throw Error('Invalid or incomplete GLB')
  }
  return new Uint8Array(buffer)
}

export function showRetry(){
  const status=document.getElementById('status')
  const retry=document.createElement('button')
  retry.textContent='Try again'
  retry.onclick=()=>location.reload()
  status.replaceChildren('Could not load the 3D model.',retry)
}
