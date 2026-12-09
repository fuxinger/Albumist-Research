function firstConv(model,im,api){
 const fail=(b,m)=>{if(!b)throw Error(m)},str=a=>String.fromCharCode(...a);
 function fields(a){let p=0;const v=()=>{let n=0,m=1;for(let i=0;i<10;i++){fail(p<a.length,'varint bounds');let b=a[p++];n+=(b&127)*m;if(b<128)return n;m*=128;}throw Error('varint');};let out=[];while(p<a.length){let t=v(),k=t>>>3,w=t&7;if(w===0)out.push([k,v()]);else if(w===2){let n=v();out.push([k,a.subarray(p,p+n)]);p+=n;}else if(w===5){out.push([k,a.subarray(p,p+4)]);p+=4;}else if(w===1){out.push([k,a.subarray(p,p+8)]);p+=8;}else throw Error('wire');fail(p<=a.length,'bounds');}return out;}
 const g=fields(fields(model).find(x=>x[0]===7)[1]),nodes=g.filter(x=>x[0]===1).map(x=>fields(x[1])),n=nodes[0],ins=n.filter(x=>x[0]===1).map(x=>str(x[1])),attrs=Object.fromEntries(n.filter(x=>x[0]===5).map(x=>{let a=fields(x[1]);return [str(a.find(x=>x[0]===1)[1]),a.filter(x=>x[0]===3||x[0]===8).map(x=>x[1])];}));
 fail(str(n.find(x=>x[0]===4)[1])==='Conv'&&ins.join(',')==='data,1532,1533','first node');
 for(const [k,v] of Object.entries({dilations:[1,1],group:[1],kernel_shape:[3,3],pads:[1,1,1,1],strides:[2,2]}))fail(JSON.stringify(attrs[k])===JSON.stringify(v),'attribute '+k);
 const tensors=g.filter(x=>x[0]===5).map(x=>fields(x[1]));
 function tensor(name,dims){const t=tensors.find(t=>str(t.find(x=>x[0]===8)[1])===name),raw=t.find(x=>x[0]===9)[1];fail(t.find(x=>x[0]===2)[1]===1&&JSON.stringify(t.filter(x=>x[0]===1).map(x=>x[1]))===JSON.stringify(dims)&&raw.length===dims.reduce((a,b)=>a*b,1)*4,'tensor shape');let d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);return Float32Array.from({length:raw.length/4},(_,i)=>d.getFloat32(i*4,true));}
 const w=tensor('1532',[24,3,3,3]),b=tensor('1533',[24]),N=320,O=160,P=O*O,x=new Float32Array(3*N*N),mean=[103.53,116.28,123.675],scale=[.017429,.017507,.017125];
 for(let c=0;c<3;c++)for(let y=0;y<N;y++)for(let z=0;z<N;z++){let iy=Math.floor((y+.5)*im.height/N),ix=Math.floor((z+.5)*im.width/N);x[(c*N+y)*N+z]=(im.data[(iy*im.width+ix)*3+2-c]-mean[c])*scale[c];}
 const out=new Float32Array(24*P),alt=new Float64Array(24*P);
 for(let k=0;k<24;k++)for(let y=0;y<O;y++)for(let z=0;z<O;z++){let sum=b[k];for(let c=0;c<3;c++)for(let j=0;j<3;j++)for(let i=0;i<3;i++){let iy=y*2+j-1,ix=z*2+i-1;if(iy>=0&&iy<N&&ix>=0&&ix<N)sum+=x[(c*N+iy)*N+ix]*w[((k*3+c)*3+j)*3+i];}out[k*P+y*O+z]=sum;}
 // Independent scatter order: kernel tap, then all output sites with that tap.
 for(let k=0;k<24;k++){alt.fill(b[k],k*P,(k+1)*P);for(let i=0;i<3;i++)for(let j=0;j<3;j++)for(let c=0;c<3;c++){let coeff=w[((k*3+c)*3+j)*3+i];for(let y=0;y<O;y++){let iy=y*2+j-1;if(iy<0||iy>=N)continue;for(let z=0;z<O;z++){let ix=z*2+i-1;if(ix>=0&&ix<N)alt[k*P+y*O+z]+=x[(c*N+iy)*N+ix]*coeff;}}}}
 let max=0,min=Infinity,high=-Infinity;for(let i=0;i<out.length;i++){fail(Number.isFinite(out[i])&&Number.isFinite(alt[i]),'finite');max=Math.max(max,Math.abs(out[i]-Math.fround(alt[i])));min=Math.min(min,out[i]);high=Math.max(high,out[i]);}fail(max<=1e-5,'arithmetic disagreement');
 let changed=false;for(let y=1;y<O&&!changed;y++)for(let z=1;z<O;z++){let delta=x[(y*2-1)*N+z*2-1]*.125;if(Math.fround(alt[y*O+z]+delta)!==out[y*O+z]){changed=true;break;}}fail(changed,'negative control');
 const hash=a=>api.sha256(new Uint8Array(a.buffer,a.byteOffset,a.byteLength)),ops={};for(const n of nodes){let k=str(n.find(x=>x[0]===4)[1]);ops[k]=(ops[k]||0)+1;}
 return {operators:nodes.length,ops,initializers:tensors.length,outputs:out.length,maxAbsDifference:max,min,high,inputSHA256:hash(x),activationSHA256:hash(out),negativeControl:changed};
}
