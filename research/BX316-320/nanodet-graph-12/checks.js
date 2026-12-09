function nanoChecks(){const t=(s,d)=>nt(s,Float32Array.from(d)),a=(v)=>({axis:[v]}),eq=(got,s,d,name)=>{assertN(JSON.stringify(got.s)===JSON.stringify(s)&&got.d.length===d.length&&d.every((v,i)=>Math.abs(v-got.d[i])<1e-6),name)};let n=0;const check=(op,v,attrs,s,d)=>{eq(nanoOp(op,v,attrs)[0],s,d,op);n++};let x=t([1,2,2,2],[1,2,3,4,5,6,7,8]);
check('Conv',[x,t([2,1,1,1],[2,3]),t([2],[1,-1])],{strides:[1,1],pads:[0,0,0,0],dilations:[1,1],kernel_shape:[1,1],group:[2]},[1,2,2,2],[3,5,7,9,14,17,20,23]);
check('Conv',[t([1,1,2,2],[1,2,3,4]),t([1,1,3,3],[1,1,1,1,1,1,1,1,1]),t([1],[0])],{strides:[2,2],pads:[1,1,1,1],dilations:[1,1],kernel_shape:[3,3],group:[1]},[1,1,1,1],[10]);
check('MaxPool',[t([1,1,2,2],[-4,-3,-2,-1])],{kernel_shape:[2,2],strides:[1,1],pads:[1,1,0,0],ceil_mode:[0]},[1,1,2,2],[-4,-3,-2,-1]);
check('LeakyRelu',[t([2],[-2,3])],{alpha:[.1]},[2],[-.2,3]);check('Sigmoid',[t([3],[-Math.log(3),0,Math.log(3)])],{},[3],[.25,.5,.75]);
check('Concat',[t([2,1],[1,2]),t([2,2],[3,4,5,6])],a(1),[2,3],[1,3,4,2,5,6]);
const split=nanoOp('Split',[t([2,3],[1,2,3,4,5,6])],{axis:[1],split:[1,2]});eq(split[0],[2,1],[1,4],'split0');eq(split[1],[2,2],[2,3,5,6],'split1');n++;
check('Reshape',[t([2,3],[1,2,3,4,5,6]),t([2],[0,-1])],{},[2,3],[1,2,3,4,5,6]);
check('Transpose',[t([2,3],[1,2,3,4,5,6])],{perm:[1,0]},[3,2],[1,4,2,5,3,6]);
check('Slice',[t([2,4],[1,2,3,4,5,6,7,8]),t([1],[1]),t([1],[4]),t([1],[1]),t([1],[2])],{},[2,2],[2,4,6,8]);
check('Resize',[t([1,1,2,2],[0,2,4,6]),undefined,t([4],[1,1,2,2])],{mode:['linear'],coordinate_transformation_mode:['pytorch_half_pixel']},[1,1,4,4],[0,.5,1.5,2,1,1.5,2.5,3,3,3.5,4.5,5,4,4.5,5.5,6]);
check('Add',[t([2],[1,2]),t([2],[3,-1])],{},[2],[4,1]);let rejected=0;for(const f of [()=>nanoOp('Unknown',[x],{}),()=>nanoOp('Add',[x,t([1],[0])],{}),()=>nanoOp('Reshape',[x,t([2],[-1,-1])],{})]){try{f()}catch(e){rejected++}}assertN(rejected===3,'negative controls');return {operatorCases:n,rejected}}
