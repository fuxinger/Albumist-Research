
export void pruefe(uniform float bild[], uniform float baum[], uniform float noise[], uniform int n, uniform float laub) {
    uniform Welt w;
    uniform int start[65],idx[64];
    uniform float m[64],m8[1];
    w.bn=8; w.bx0=0; w.by1=64; w.baum=baum;
    w.n3=noise; w.n3n=32; w.laubnah=laub;
    m8[0]=30;
    for(uniform int j=0;j<64;j++){start[j]=j;idx[j]=0;m[j]=30;}
    start[64]=64; w.bstart=start; w.bidx=idx; w.bmax=m; w.bmax8=m8;
    foreach(i=0 ... n*n) {
        float x=26.f+12.f*((i%n)+.5f)/n, z=-1.f+16.f*((i/n)+.5f)/n;
        float t=0,tief=0;
        int id=-1;
        V3 nn=v3(0,0,0);
        bool hit=baeume(w,v3(x,39.f,z),v3(0,-1,0),0.f,14.f,.002f,.5f,t,id,nn,tief);
        bild[6*i]=hit?t:0.f;
        bild[6*i+1]=hit?nn.x:0.f;
        bild[6*i+2]=hit?nn.y:0.f;
        bild[6*i+3]=hit?nn.z:0.f;
        bild[6*i+4]=hit?floatbits(id):0.f;
        bild[6*i+5]=hit?tief:0.f;
    }
}
