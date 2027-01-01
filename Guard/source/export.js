// Minimal uncompressed single-strip TIFF. Source is little-endian float32 XYZ.
function tiff(samples,w,h,floats){
 const tags=[[256,4,w],[257,4,h],[258,3,floats?32:8],[259,3,1],[262,3,1],
             [273,4,160],[277,3,1],[278,4,h],[279,4,samples.byteLength],[284,3,1],[339,3,floats?3:1]];
 const out=new Uint8Array(160+samples.byteLength),v=new DataView(out.buffer);
 v.setUint16(0,0x4949,true);v.setUint16(2,42,true);v.setUint32(4,8,true);v.setUint16(8,tags.length,true);
 tags.forEach(([tag,kind,value],i)=>{const b=10+12*i;v.setUint16(b,tag,true);v.setUint16(b+2,kind,true);v.setUint32(b+4,1,true);v.setUint32(b+8,value,true)});
 out.set(new Uint8Array(samples.buffer,samples.byteOffset,samples.byteLength),160);return out;
}
const encode=s=>new TextEncoder().encode(s);
const crcTable=Array.from({length:256},(_,n)=>{for(let i=0;i<8;i++)n=(n>>>1)^((n&1)?0xedb88320:0);return n>>>0});
function archive(files){
 const parts=[],central=[];let start=0,total=0;
 for(const [name,bytes] of files){
  const file=encode(name),size=bytes.length;
  let crc=0xffffffff;for(const byte of bytes)crc=(crc>>>8)^crcTable[(crc^byte)&255];crc=(~crc)>>>0;
  const local=new Uint8Array(30+file.length),v=new DataView(local.buffer);
  v.setUint32(0,0x04034b50,true);v.setUint16(4,20,true);v.setUint16(12,33,true);
  v.setUint32(14,crc,true);v.setUint32(18,size,true);v.setUint32(22,size,true);v.setUint16(26,file.length,true);local.set(file,30);
  const dir=new Uint8Array(46+file.length),d=new DataView(dir.buffer);
  d.setUint32(0,0x02014b50,true);d.setUint16(4,20,true);dir.set(local.subarray(4,30),6);
  d.setUint32(42,start,true);dir.set(file,46);
  parts.push(local,bytes);central.push(dir);start+=local.length+size;total+=dir.length;
 }
 const end=new Uint8Array(22),v=new DataView(end.buffer);
 v.setUint32(0,0x06054b50,true);v.setUint16(8,files.length,true);v.setUint16(10,files.length,true);
 v.setUint32(12,total,true);v.setUint32(16,start,true);
 return new Blob([...parts,...central,end],{type:'application/zip'});
}
function makeCopy(){
 if(new Uint8Array(new Uint16Array([1]).buffer)[0]!==1)throw Error('Needs a little-endian browser');
 const w=data.width,h=data.height,count=w*h,raw=atob(data.source);
 if(raw.length!==count*12)throw Error('Invalid source dimensions');
 const original=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)original[i]=raw.charCodeAt(i);
 const xyz=new Float32Array(original.buffer),mask=new Uint8Array(count);
 const planes=[new Float32Array(count),new Float32Array(count),new Float32Array(count)];
 let edits=0,known=0;const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
 cards.forEach((c,i)=>{
  if(choices[i]!=='Include')return;
  if(!c.allowed||c.n!==c.indices.length||c.values.length!==c.n||c.flags.filter(f=>!f).length!==c.n||!c.n||c.hold)throw Error('Invalid patch');
  c.indices.forEach((j,k)=>{
   if(!Number.isInteger(j)||j<0||j>=count||mask[j]||c.values[k].length!==3)throw Error('Index conflict');
   for(let a=0;a<3;a++){
    const value=c.values[k][a];if(xyz[3*j+a]!==-1||!Number.isFinite(value)||value<=0)throw Error('Coordinate conflict');
    planes[a][j]=value;
   }
   mask[j]=1;edits++;
  });
 });
 if(!edits)throw Error('Choose at least one proposal');
 for(let j=0;j<count;j++){
  if(!mask[j]&&xyz[j*3]>0)known++;
  for(let a=0;a<3;a++){
   if(!mask[j])planes[a][j]=xyz[3*j+a];
   const value=planes[a][j];
   if(value>0){lo[a]=Math.min(lo[a],value);hi[a]=Math.max(hi[a],value)}
  }
 }
 if(known!==data.measured)throw Error('Known vertex count changed');
 const id='threadline-guard-'+data.sha256.slice(0,10)+'-'+Date.now()+'.tifxyz',prefix=id+'/';
 const meta={uuid:id,format:'tifxyz',type:'seg',scale:data.scale,bbox:[lo,hi]};
 const log={status:'Experimental working copy. Physical continuity unverified.',scan:data.scan,segment:data.segment,
   input_xyz_sha256:data.sha256,proposals_sha256:data.proposalHash,known_preserved:known,proposed_vertices:edits,
   choices:cards.map((c,i)=>({row:c.row,col:c.col,vertices:c.n,decision:choices[i],total:c.total,withheld:c.total-c.n,policy:'Guard',key:c.key,hold:c.hold||null})),skipped:data.skipped};
 const files=planes.map((arr,i)=>[prefix+'xyz'[i]+'.tif',tiff(arr,w,h,true)]);
 files.push([prefix+'proposed.tif',tiff(mask,w,h,false)],[prefix+'meta.json',encode(JSON.stringify(meta,null,2))],
             [prefix+'review.json',encode(JSON.stringify(log,null,2))]);
 return {blob:archive(files),name:id+'.zip',edits};
}
$('export').onclick=()=>{
 try{
  const {blob,name,edits}=makeCopy(),a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000);
  $('result').textContent='Prepared a local ZIP with '+edits+' proposed vertices. Check your downloads.';
 }catch(e){$('result').textContent='Export stopped. '+e.message}
};

