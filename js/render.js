'use strict';
// Ursuppe – WebGL2-Darstellung.
// Kette: Hintergrund -> Nährstoffe -> Membranfeld (Metaballs) -> Körper ->
// Zelldetails -> Funken -> Bloom -> Abschluss (ACES, Farbsaum, Vignette, Korn, Dithering).
(function () {
  const U = window.U;
  const { T, C } = U;

  // ------------------------------------------------------------------ GLSL
  const HEAD = '#version 300 es\nprecision highp float;\nprecision highp int;\n';

  // Simplex-Rauschen 2D nach Ashima Arts / Stefan Gustavson (MIT-Lizenz)
  const NOISE = `
vec3 _m289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
vec2 _m289(vec2 x){return x-floor(x*(1.0/289.0))*289.0;}
vec3 _perm(vec3 x){return _m289(((x*34.0)+1.0)*x);}
float snoise(vec2 v){
  const vec4 C=vec4(0.211324865405187,0.366025403784439,-0.577350269189626,0.024390243902439);
  vec2 i=floor(v+dot(v,C.yy)); vec2 x0=v-i+dot(i,C.xx);
  vec2 i1=(x0.x>x0.y)?vec2(1.0,0.0):vec2(0.0,1.0);
  vec4 x12=x0.xyxy+C.xxzz; x12.xy-=i1; i=_m289(i);
  vec3 p=_perm(_perm(i.y+vec3(0.0,i1.y,1.0))+i.x+vec3(0.0,i1.x,1.0));
  vec3 m=max(0.5-vec3(dot(x0,x0),dot(x12.xy,x12.xy),dot(x12.zw,x12.zw)),0.0);
  m=m*m; m=m*m;
  vec3 x=2.0*fract(p*C.www)-1.0; vec3 h=abs(x)-0.5; vec3 ox=floor(x+0.5); vec3 a0=x-ox;
  m*=1.79284291400159-0.85373472095314*(a0*a0+h*h);
  vec3 g; g.x=a0.x*x0.x+h.x*x0.y; g.yz=a0.yz*x12.xz+h.yz*x12.yw;
  return 130.0*dot(m,g);
}
float hash12(vec2 p){vec3 p3=fract(vec3(p.xyx)*0.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
vec2 hash22(vec2 p){vec3 p3=fract(vec3(p.xyx)*vec3(0.1031,0.1030,0.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.xx+p3.yz)*p3.zy);}
`;

  const FS_TRI = HEAD + `
out vec2 vUv;
void main(){
  vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  vUv=p; gl_Position=vec4(p*2.0-1.0,0.0,1.0);
}`;

  // Welt <-> Bildschirm: uCam = (x, y, zoom in Pufferpixeln je Einheit)
  const CAM = `
uniform vec3 uCam; uniform vec2 uRes; uniform float uTime;
vec2 toWorld(vec2 uv){ return uCam.xy + vec2(uv.x-0.5, 0.5-uv.y)*uRes/uCam.z; }
vec4 toClip(vec2 w){ vec2 s=(w-uCam.xy)*uCam.z*2.0/uRes; return vec4(s.x,-s.y,0.0,1.0); }
`;

  // ---------------------------------------------------------- Hintergrund
  const BG_FS = HEAD + CAM + NOISE + `
in vec2 vUv; out vec4 o;
uniform vec2 uSun; uniform float uLight; uniform float uDish; uniform float uZoom;
float caustic(vec2 p, float t){
  float a=1.0-abs(snoise(p+vec2(t*0.11,-t*0.07)));
  float b=1.0-abs(snoise(p*1.31+vec2(-t*0.09,t*0.12)+3.7));
  return pow(a,7.0)*0.7+pow(b,9.0)*0.5+pow(a*b,5.0)*0.9;
}
// Schwebteilchen: ein Zufallspunkt je Gitterzelle, weich gezeichnet
float motes(vec2 w, float scale, float size, float blur, float t){
  vec2 p=w/scale; vec2 id=floor(p); float acc=0.0;
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){
    vec2 c=id+vec2(i,j); vec2 h=hash22(c);
    vec2 pos=c+0.5+0.38*vec2(sin(t*0.3+h.x*6.28),cos(t*0.23+h.y*6.28));
    float d=length(p-pos)*scale;
    float s=size*(0.4+h.y);
    acc+=smoothstep(s+blur,s-blur*0.3,d)*(0.35+0.65*h.x)*step(0.45,h.y);
  }
  return acc;
}
void main(){
  vec2 w=toWorld(vUv);
  float t=uTime;
  float r=length(w);
  float dl=length(w-uSun);
  float light=uLight*(0.07+0.93*exp(-dl*dl/(2.0*620.0*620.0)));
  // Wasser: tiefes Blaugrün, zur Lichtquelle hin wärmer und heller
  vec3 deep=vec3(0.003,0.011,0.017);
  vec3 lit=vec3(0.018,0.075,0.088);
  vec3 col=mix(deep,lit,light);
  col+=vec3(0.12,0.09,0.04)*pow(light,3.0)*0.35;
  // Kaustik in zwei Tiefen; beim Herauszoomen leiser, sonst flimmert sie
  float zf=smoothstep(0.12,0.9,uZoom);
  float cs=caustic(w*0.0042,t)*0.9+caustic(w*0.0091+11.0,t*1.3)*0.45*zf;
  col+=vec3(0.12,0.3,0.3)*cs*(0.05+light*0.38)*mix(0.45,1.0,zf);
  // grobe Wolken aus gelöstem Material
  float cloud=snoise(w*0.0009+vec2(t*0.004,0.0))*0.5+0.5;
  col*=0.75+0.5*cloud;
  // Schwebteilchen mit Tiefenunschärfe (Parallaxe über die Kamera)
  vec2 wf=uCam.xy+(w-uCam.xy)*0.55;
  col+=vec3(0.35,0.55,0.55)*motes(w,70.0,1.1,0.9,t)*0.10*(0.3+light);
  col+=vec3(0.25,0.45,0.5)*motes(wf+300.0,160.0,6.0,7.0,t*0.6)*0.035;
  vec2 wn=uCam.xy+(w-uCam.xy)*1.8;
  col+=vec3(0.4,0.65,0.7)*motes(wn-500.0,260.0,18.0,22.0,t*0.4)*0.03;
  // Rand der Schale: Glas mit Lichtkante
  float rim=r-uDish;
  float glass=smoothstep(-6.0,30.0,rim);
  col=mix(col,vec3(0.006,0.014,0.02)+vec3(0.02,0.05,0.06)*cloud,glass);
  float edge=exp(-abs(rim-4.0)/4.0);
  float ang=atan(w.y-uSun.y,w.x-uSun.x);
  col+=vec3(0.45,0.8,0.85)*edge*(0.25+0.6*pow(max(0.0,cos(atan(w.y,w.x)-atan(uSun.y,uSun.x)+3.14159)),2.0)) ;
  col+=vec3(0.3,0.55,0.6)*exp(-abs(rim+22.0)/10.0)*0.12;
  // weicher Lichtkegel der Lampe
  col+=vec3(0.5,0.42,0.25)*exp(-dl*dl/(2.0*140.0*140.0))*0.10*uLight;
  o=vec4(col,1.0);
}`;

  // --------------------------------------------------------- Instanz-Quads
  // a0: x, y, Größe, Drehung | a1: r, g, b, Typ | a2: Phase, Aktivität, p1, p2
  const INST_VS = HEAD + CAM + `
layout(location=0) in vec4 a0; layout(location=1) in vec4 a1; layout(location=2) in vec4 a2;
uniform float uSpread;
out vec2 vLocal; out vec4 vCol; out vec4 vP; flat out int vType; out vec2 vWorld;
void main(){
  vec2 c=vec2(float(gl_VertexID&1),float(gl_VertexID>>1))*2.0-1.0;
  int ty=int(a1.w+0.5);
  float cs=cos(a0.w), sn=sin(a0.w);
  vec2 loc; vec2 off;
  vP=a2;
  if(ty==10||ty==11){
    // Geißel und Stachel: vom Zellrand nach außen; a0.z = Breiteneinheit, a2.z = Länge, a2.w = halbe Höhe
    float len=a2.z; float unit=a0.z;
    loc=vec2((c.x*0.5+0.5)*len, c.y*a2.w);
    off=loc;
    vLocal=loc/unit;
    vP.z=len/unit;
  } else {
    off=c*a0.z*uSpread; vLocal=c*uSpread;
  }
  vec2 w=a0.xy+vec2(off.x*cs-off.y*sn, off.x*sn+off.y*cs);
  vWorld=w; vCol=a1; vType=ty;
  gl_Position=toClip(w);
}`;

  const FIELD_FS = HEAD + `
in vec2 vLocal; in vec4 vCol; in vec4 vP; flat in int vType; in vec2 vWorld; out vec4 o;
uniform float uSpread;
void main(){
  float d2=dot(vLocal,vLocal)/(uSpread*uSpread);
  float w=max(0.0,1.0-d2); w=w*w*w;
  o=vec4(vCol.rgb*w,w);
}`;

  // Körper: Feld zu Membran, Zytoplasma, Körnchen, Glanz
  const BODY_FS = HEAD + CAM + NOISE + `
in vec2 vUv; out vec4 o;
uniform sampler2D tField; uniform vec2 uFieldRes; uniform float uFieldScale; uniform float uCellPx;
void main(){
  vec4 f=texture(tField,vUv);
  float a=f.a*uFieldScale;
  float th=0.5;
  if(a<th-0.12){ o=vec4(0.0); return; }
  vec3 col=f.rgb/max(f.a,1e-4);
  vec2 px=1.0/uFieldRes;
  float ax=texture(tField,vUv+vec2(px.x,0.0)).a-texture(tField,vUv-vec2(px.x,0.0)).a;
  float ay=texture(tField,vUv+vec2(0.0,px.y)).a-texture(tField,vUv-vec2(0.0,px.y)).a;
  vec2 g=vec2(ax,ay)*uFieldScale*uCellPx*0.35;
  vec3 n=normalize(vec3(-g,1.0));
  float aa=fwidth(a)*1.2+0.004;
  float cover=smoothstep(th-aa,th+aa,a);
  float band=1.0-smoothstep(th,th+0.22,a);
  float inner=smoothstep(th+0.05,1.4,a);
  vec2 w=toWorld(vUv);
  float gran=snoise(w*0.32+vec2(uTime*0.15,-uTime*0.11))*0.5+0.5;
  float gran2=snoise(w*0.9-uTime*0.2)*0.5+0.5;
  vec3 l=normalize(vec3(-0.45,0.55,0.7));
  float diff=max(dot(n,l),0.0);
  float spec=pow(max(dot(reflect(-l,n),vec3(0.0,0.0,1.0)),0.0),28.0);
  // Zytoplasma: durchscheinend, zum Rand hin dichter
  vec3 cyto=col*(0.22+0.18*gran+0.35*pow(gran2,6.0));
  cyto*=0.8+0.4*diff;
  vec3 mem=col*1.7+vec3(0.12);
  float wall=exp(-pow((a-th-0.1)/0.035,2.0));
  vec3 c=mix(cyto,mem,band);
  c-=col*wall*0.25;
  c+=vec3(0.9,0.97,1.0)*spec*0.55*(0.4+band);
  // Farbsaum an der Membran wie unter dem Mikroskop
  c+=vec3(0.0,0.25,0.35)*pow(band,3.0)*0.35;
  float alpha=cover*mix(0.62+0.2*inner,1.0,band);
  o=vec4(c*alpha,alpha);
}`;

  // Zelldetails je Typ als Distanzfelder
  const DETAIL_FS = HEAD + NOISE + `
in vec2 vLocal; in vec4 vCol; in vec4 vP; flat in int vType; in vec2 vWorld; out vec4 o;
uniform float uTime;
float sdHex(vec2 p,float r){const vec3 k=vec3(-0.866025404,0.5,0.577350269);p=abs(p);p-=2.0*min(dot(k.xy,p),0.0)*k.xy;p-=vec2(clamp(p.x,-k.z*r,k.z*r),r);return length(p)*sign(p.y);}
float sdEll(vec2 p, vec2 r){ float k=length(p/r); return (k-1.0)*min(r.x,r.y); }
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
vec4 over(vec4 base, vec3 c, float a){ return vec4(mix(base.rgb,c,a), base.a+a*(1.0-base.a)); }
void main(){
  vec2 p=vLocal; float t=uTime; float ph=vP.x; float act=vP.y;
  vec4 r=vec4(0.0);
  float px=fwidth(p.x)*1.2+0.002;
  if(vType==0){ // Grünzelle: Chloroplasten
    for(int k=0;k<4;k++){
      float fk=float(k);
      float a=ph+fk*1.571+t*0.35;
      vec2 c=vec2(cos(a),sin(a))*(0.34+0.1*sin(ph*3.0+fk));
      vec2 q=rot(a*1.3+fk)*(p-c);
      float d=sdEll(q,vec2(0.27,0.15));
      float m=smoothstep(px,-px,d);
      float stripes=0.75+0.25*sin(q.x*40.0);
      r=over(r,vec3(0.25,0.95,0.35)*stripes*1.4,m*0.9);
      r=over(r,vec3(0.7,1.0,0.6),smoothstep(0.03,0.0,abs(d+0.02))*m*0.6);
    }
  } else if(vType==1){ // Mundzelle: Wimpernkranz um eine Öffnung
    float ang=atan(p.y,p.x); float rr=length(p);
    float open=0.24+0.14*act*(0.5+0.5*sin(t*14.0+ph));
    float cil=smoothstep(0.35,0.9,sin(ang*14.0+t*(4.0+act*10.0)+ph));
    float ring=smoothstep(0.55,0.62,rr)*smoothstep(0.98,0.8,rr);
    r=over(r,vec3(1.0,0.45,0.55)*1.3,ring*cil*0.8);
    float lip=smoothstep(open+0.14,open+0.06,rr);
    r=over(r,vec3(0.9,0.2,0.32),lip*0.9);
    float hole=smoothstep(open+px,open-px,rr);
    r=over(r,vec3(0.06,0.0,0.02),hole);
    r=over(r,vec3(1.0,0.6,0.7),smoothstep(0.02,0.0,abs(rr-open-0.02))*0.6);
  } else if(vType==2){ // Geißelzelle: Basalkörper
    float d=length(p-vec2(0.35,0.0));
    r=over(r,vec3(0.5,0.85,1.0)*1.6,smoothstep(0.22,0.1,d));
    r=over(r,vec3(0.3,0.6,1.0),smoothstep(0.02,0.0,abs(length(p)-0.55))*0.35);
  } else if(vType==3){ // Auge
    float blink=smoothstep(0.985,1.0,fract(t*0.13+ph*0.37));
    vec2 q=p; q.y/=max(0.08,1.0-blink*0.95);
    float d=length(q);
    float scl=smoothstep(0.78+px,0.78-px,d);
    vec3 sclera=vec3(0.86,0.9,0.95)*(0.75+0.25*(1.0-d));
    r=over(r,sclera,scl);
    vec2 look=vec2(vP.z,vP.w)*0.25;
    float di=length(q-look);
    vec3 iris=mix(vec3(0.2,0.55,0.9),vec3(0.1,0.9,0.75),0.5+0.5*sin(ph))*(0.7+0.4*sin(atan(q.y-look.y,q.x-look.x)*18.0)*0.3);
    r=over(r,iris,smoothstep(0.42+px,0.42-px,di)*scl);
    r=over(r,vec3(0.0),smoothstep(0.2+px,0.2-px,di)*scl);
    r=over(r,vec3(1.3),smoothstep(0.1,0.04,length(q-look-vec2(-0.12,-0.14)))*scl);
    r=over(r,vec3(0.05,0.1,0.15),smoothstep(0.03,0.0,abs(d-0.78))*0.8);
  } else if(vType==4){ // Panzer: Sechseckplatte mit Fase
    float d=sdHex(rot(ph)*p,0.72);
    float m=smoothstep(px,-px,d);
    float bevel=smoothstep(-0.18,0.0,d);
    vec2 gdir=normalize(p+1e-4);
    float shade=0.65+0.45*dot(gdir,normalize(vec2(-0.6,-0.8)))*bevel;
    vec3 c=vec3(1.0,0.66,0.28)*shade*(0.8+0.2*snoise(p*6.0+ph));
    r=over(r,c,m*0.92);
    r=over(r,vec3(1.0,0.9,0.7),smoothstep(0.03,0.0,abs(d+0.02))*m*0.7);
    r=over(r,vec3(1.4,1.2,1.0),smoothstep(0.16,0.0,length(p-vec2(-0.25,-0.3)))*0.5*m);
  } else if(vType==5){ // Stachelzelle: Kern
    float d=length(p);
    r=over(r,vec3(0.85,0.55,1.0)*1.3,smoothstep(0.3,0.15,d));
    r=over(r,vec3(0.6,0.35,0.9),smoothstep(0.03,0.0,abs(d-0.5))*0.5);
  } else if(vType==6){ // Zellkern im Zentrum
    float wob=0.04*sin(atan(p.y,p.x)*3.0+t*1.5+ph);
    float d=length(p)-0.46-wob;
    float m=smoothstep(px,-px,d);
    float chrom=snoise(p*5.0+ph+t*0.1)*0.5+0.5;
    vec3 c=mix(vec3(0.25,0.18,0.45),vec3(0.55,0.4,0.85),chrom)*0.9;
    r=over(r,c,m*0.75);
    r=over(r,vec3(0.9,0.8,1.2),smoothstep(0.03,0.0,abs(d+0.015))*m*0.6);
    r=over(r,vec3(1.1,0.9,1.3),smoothstep(0.13,0.06,length(p-vec2(0.1,-0.08)))*m);
  } else if(vType==10){ // Geißel: schlagende, dünner werdende Welle
    float len=vP.z; // Länge in Breiteneinheiten
    float x=p.x; float u=x/max(len,1e-3);
    float amp=2.4*u*(0.6+0.4*act);
    float y=sin(x*0.55-t*(8.0+act*12.0)+ph)*amp;
    float wdt=mix(0.55,0.12,u);
    float d=abs(p.y-y);
    float m=smoothstep(wdt+0.25,wdt-0.15,d)*smoothstep(1.0,0.85,u);
    r=vec4(vec3(0.55,0.85,1.0)*(1.1+0.6*(1.0-u)),m*0.85);
  } else if(vType==11){ // Stachel: gläserner Dorn
    float len=vP.z;
    float u=p.x/max(len,1e-3);
    float half_=mix(1.0,0.0,u);
    float d=abs(p.y)-half_;
    float m=smoothstep(0.15,-0.15,d)*step(0.0,u);
    float edge=smoothstep(0.35,0.0,abs(d));
    vec3 c=mix(vec3(0.55,0.35,0.85),vec3(1.0,0.85,1.2),edge);
    r=vec4(c*1.2,m*(0.55+0.45*edge));
  } else if(vType==12){ // Auswahlring
    float d=abs(length(p)-0.9);
    float ang=atan(p.y,p.x);
    float dash=step(0.0,sin(ang*18.0+t*2.0));
    float m=smoothstep(0.035,0.0,d)*(0.35+0.65*dash);
    r=vec4(vec3(0.7,1.0,0.95)*1.6,m);
    r.a+=smoothstep(0.08,0.0,d)*0.1*smoothstep(1.0,0.97,length(p));
  }
  o=vec4(r.rgb*r.a,r.a);
}`;

  // Leuchtpunkte: Nährstoffe, Funken, Ringe
  const GLOW_VS = HEAD + CAM + `
layout(location=0) in vec4 a0; layout(location=1) in vec4 a1;
out vec2 vLocal; out vec4 vCol; flat out int vKind;
void main(){
  vec2 c=vec2(float(gl_VertexID&1),float(gl_VertexID>>1))*2.0-1.0;
  vLocal=c; vCol=vec4(a1.rgb,a0.w); vKind=int(a1.w+0.5);
  gl_Position=toClip(a0.xy+c*a0.z);
}`;
  const GLOW_FS = HEAD + `
in vec2 vLocal; in vec4 vCol; flat in int vKind; out vec4 o;
void main(){
  float d=length(vLocal); float v;
  if(vKind==1){ v=smoothstep(0.08,0.0,abs(d-0.85))*0.9+smoothstep(1.0,0.0,d)*0.05; }
  else { v=exp(-d*d*9.0)+exp(-d*d*60.0)*1.5; }
  v*=smoothstep(1.0,0.9,d);
  o=vec4(vCol.rgb*v*vCol.a,0.0);
}`;

  // ------------------------------------------------------------- Bloom
  const BRIGHT_FS = HEAD + `
in vec2 vUv; out vec4 o; uniform sampler2D tSrc; uniform float uThresh;
void main(){
  vec3 c=texture(tSrc,vUv).rgb;
  float b=max(c.r,max(c.g,c.b));
  float soft=clamp(b-uThresh+0.25,0.0,0.5); soft=soft*soft*2.0;
  float w=max(soft,b-uThresh)/max(b,1e-4);
  o=vec4(c*w,1.0);
}`;
  const DOWN_FS = HEAD + `
in vec2 vUv; out vec4 o; uniform sampler2D tSrc; uniform vec2 uTexel;
void main(){
  vec2 d=uTexel;
  vec3 c=texture(tSrc,vUv).rgb*4.0;
  c+=texture(tSrc,vUv+vec2(-d.x,-d.y)).rgb+texture(tSrc,vUv+vec2(d.x,-d.y)).rgb;
  c+=texture(tSrc,vUv+vec2(-d.x,d.y)).rgb+texture(tSrc,vUv+vec2(d.x,d.y)).rgb;
  o=vec4(c/8.0,1.0);
}`;
  const UP_FS = HEAD + `
in vec2 vUv; out vec4 o; uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uW;
void main(){
  vec2 d=uTexel;
  vec3 c=texture(tSrc,vUv).rgb*4.0;
  c+=(texture(tSrc,vUv+vec2(d.x,0.0)).rgb+texture(tSrc,vUv-vec2(d.x,0.0)).rgb+texture(tSrc,vUv+vec2(0.0,d.y)).rgb+texture(tSrc,vUv-vec2(0.0,d.y)).rgb)*2.0;
  c+=texture(tSrc,vUv+d).rgb+texture(tSrc,vUv-d).rgb+texture(tSrc,vUv+vec2(d.x,-d.y)).rgb+texture(tSrc,vUv+vec2(-d.x,d.y)).rgb;
  o=vec4(c/16.0*uW,1.0);
}`;
  const FINAL_FS = HEAD + `
in vec2 vUv; out vec4 o;
uniform sampler2D tScene; uniform sampler2D tBloom; uniform vec2 uRes; uniform float uTime; uniform float uBloom;
float hash12(vec2 p){vec3 p3=fract(vec3(p.xyx)*0.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14),0.0,1.0);}
float ditherRandom(vec2 co){float dt=dot(co,vec2(12.9898,78.233));return fract(sin(mod(dt,3.14))*43758.5453);}
vec3 dither(vec3 c){vec3 s=vec3(0.25/255.0,-0.25/255.0,0.25/255.0);return c+mix(2.0*s,-2.0*s,ditherRandom(gl_FragCoord.xy));}
void main(){
  vec2 uv=vUv; vec2 cc=uv-0.5; float r2=dot(cc,cc);
  vec2 ca=cc*r2*0.012;
  vec3 col;
  col.r=texture(tScene,uv-ca).r;
  col.g=texture(tScene,uv).g;
  col.b=texture(tScene,uv+ca).b;
  vec3 bl=texture(tBloom,uv).rgb;
  col+=bl*uBloom;
  col=aces(col*1.25);
  col=pow(col,vec3(1.0/2.2));
  float asp=uRes.x/uRes.y;
  float v=length(cc*vec2(asp>1.0?1.0:asp,asp>1.0?1.0/asp:1.0)*1.35);
  col*=mix(1.0,smoothstep(1.05,0.25,v),0.75);
  col+=(hash12(gl_FragCoord.xy+fract(uTime*7.1)*300.0)-0.5)*0.035;
  o=vec4(dither(col),1.0);
}`;

  // ---------------------------------------------------------------- Helfer
  function compile(gl, type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      const log = gl.getShaderInfoLog(s);
      throw new Error('Shader: ' + log + '\n' + src.split('\n').map((l, i) => i + 1 + ': ' + l).join('\n').slice(0, 4000));
    }
    return s;
  }
  function program(gl, vs, fs) {
    const p = gl.createProgram();
    gl.attachShader(p, compile(gl, gl.VERTEX_SHADER, vs));
    gl.attachShader(p, compile(gl, gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('Link: ' + gl.getProgramInfoLog(p));
    const u = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
    for (let i = 0; i < n; i++) {
      const info = gl.getActiveUniform(p, i);
      u[info.name] = gl.getUniformLocation(p, info.name);
    }
    return { p, u };
  }

  function hsl(h, s, l) {
    const f = (n) => {
      const k = (n + h * 12) % 12;
      return l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1));
    };
    return [f(0), f(8), f(4)];
  }
  U.hsl = hsl;

  // --------------------------------------------------------------- Renderer
  class Renderer {
    constructor(canvas, opts) {
      this.canvas = canvas;
      const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, premultipliedAlpha: false, powerPreference: 'high-performance' });
      if (!gl) throw new Error('WebGL2 wird nicht unterstützt');
      this.gl = gl;
      this.mobile = !!(opts && opts.mobile);
      this.float = !!gl.getExtension('EXT_color_buffer_float');
      gl.getExtension('EXT_color_buffer_half_float');
      this.cam = { x: 0, y: 0, zoom: 0.5 };
      this.time = 0;
      this.sparks = [];
      this.progs = {
        bg: program(gl, FS_TRI, BG_FS),
        field: program(gl, INST_VS, FIELD_FS),
        body: program(gl, FS_TRI, BODY_FS),
        detail: program(gl, INST_VS, DETAIL_FS),
        glow: program(gl, GLOW_VS, GLOW_FS),
        bright: program(gl, FS_TRI, BRIGHT_FS),
        down: program(gl, FS_TRI, DOWN_FS),
        up: program(gl, FS_TRI, UP_FS),
        final: program(gl, FS_TRI, FINAL_FS),
      };
      this.emptyVao = gl.createVertexArray();
      // Instanzpuffer
      this.instCap = 0; this.inst = null;
      this.instBuf = gl.createBuffer();
      this.instVao = gl.createVertexArray();
      gl.bindVertexArray(this.instVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.instBuf);
      for (let i = 0; i < 3; i++) {
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 48, i * 16);
        gl.vertexAttribDivisor(i, 1);
      }
      this.glowCap = 0; this.glowData = null;
      this.glowBuf = gl.createBuffer();
      this.glowVao = gl.createVertexArray();
      gl.bindVertexArray(this.glowVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.glowBuf);
      for (let i = 0; i < 2; i++) {
        gl.enableVertexAttribArray(i);
        gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16);
        gl.vertexAttribDivisor(i, 1);
      }
      gl.bindVertexArray(null);
      this.w = 0; this.h = 0;
      this.targets = null;
    }

    makeTarget(w, h, hdr) {
      const gl = this.gl;
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      const useF = hdr && this.float;
      gl.texImage2D(gl.TEXTURE_2D, 0, useF ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, useF ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      const fb = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      return { tex, fb, w, h };
    }

    resize(cssW, cssH, dpr) {
      const w = Math.max(2, Math.round(cssW * dpr)), h = Math.max(2, Math.round(cssH * dpr));
      this.dpr = dpr;
      if (w === this.w && h === this.h) return;
      const gl = this.gl;
      this.canvas.width = w; this.canvas.height = h;
      this.w = w; this.h = h;
      if (this.targets) {
        const all = [this.targets.scene, this.targets.field, ...this.targets.bloom];
        for (const t of all) { gl.deleteTexture(t.tex); gl.deleteFramebuffer(t.fb); }
      }
      const fw = Math.max(2, (w / 2) | 0), fh = Math.max(2, (h / 2) | 0);
      const bloom = [];
      let bw = fw, bh = fh;
      const levels = this.mobile ? 4 : 5;
      for (let i = 0; i < levels; i++) {
        bloom.push(this.makeTarget(Math.max(2, bw), Math.max(2, bh), true));
        bw = (bw / 2) | 0; bh = (bh / 2) | 0;
      }
      this.targets = { scene: this.makeTarget(w, h, true), field: this.makeTarget(fw, fh, true), bloom };
    }

    // Welt <-> CSS-Pixel
    screenToWorld(sx, sy) {
      const z = this.cam.zoom * this.dpr;
      return [this.cam.x + (sx * this.dpr - this.w / 2) / z, this.cam.y + (sy * this.dpr - this.h / 2) / z];
    }
    worldToScreen(wx, wy) {
      const z = this.cam.zoom * this.dpr;
      return [((wx - this.cam.x) * z + this.w / 2) / this.dpr, ((wy - this.cam.y) * z + this.h / 2) / this.dpr];
    }

    ensureInst(n) {
      if (n <= this.instCap) return;
      this.instCap = Math.max(n, this.instCap * 2, 1024);
      this.inst = new Float32Array(this.instCap * 12);
    }
    ensureGlow(n) {
      if (n <= this.glowCap) return;
      this.glowCap = Math.max(n, this.glowCap * 2, 1024);
      this.glowData = new Float32Array(this.glowCap * 8);
    }

    // Effekte aus der Simulation abholen
    consumeFx(world) {
      for (const f of world.fx) {
        if (f.k === 'birth') {
          for (let i = 0; i < 6; i++) this.spark(f.x, f.y, 30, [0.5, 1.0, 0.9], 0.8, 3, 0);
          this.spark(f.x, f.y, 0, [0.5, 1.0, 0.9], 0.6, f.r * 2.2 + 8, 1, 0.9);
        } else if (f.k === 'death') {
          const c = hsl(f.h || 0, 0.7, 0.6);
          for (let i = 0; i < 12; i++) this.spark(f.x, f.y, 60, c, 1.2, 3.5, 0);
          this.spark(f.x, f.y, 0, [1.0, 0.6, 0.5], 0.9, f.r * 2.5 + 10, 1, 1.2);
        } else if (f.k === 'food') {
          for (let i = 0; i < 10; i++) this.spark(f.x, f.y, 80, [1.0, 0.8, 0.4], 0.9, 3, 0);
        } else if (f.k === 'rad') {
          for (let i = 0; i < 24; i++) this.spark(f.x, f.y, f.r * 1.6, [0.75, 0.45, 1.0], 1.0, 4, 0);
          this.spark(f.x, f.y, 0, [0.75, 0.45, 1.0], 1.0, f.r * 2, 1, 0.9);
        }
      }
      world.fx.length = 0;
      if (this.sparks.length > 1500) this.sparks.splice(0, this.sparks.length - 1500);
    }
    spark(x, y, speed, col, life, size, kind, grow) {
      const a = Math.random() * 6.2832, s = speed * (0.3 + Math.random() * 0.7);
      this.sparks.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, col, life, max: life, size, kind, grow: grow || 0 });
    }

    render(world, dt, sel) {
      const gl = this.gl, P = this.progs, cam = this.cam;
      this.time += dt;
      const t = this.time;
      const zoom = cam.zoom * this.dpr;
      this.consumeFx(world);

      const setCam = (pr, w, h) => {
        gl.uniform3f(pr.u.uCam, cam.x, cam.y, zoom * (w / this.w));
        gl.uniform2f(pr.u.uRes, w, h);
        if (pr.u.uTime) gl.uniform1f(pr.u.uTime, t);
      };

      // --- Instanzen der Zellen aufbauen
      const orgs = world.orgs;
      let nCells = 0;
      for (const o of orgs) nCells += o.body.n;
      this.ensureInst(nCells * 2 + orgs.length + 8);
      const I = this.inst;
      const CR = C.CELL_R;
      // sichtbarer Bereich (mit Rand), um Unsichtbares zu überspringen
      const hw = this.w / 2 / zoom + 60, hh = this.h / 2 / zoom + 60;
      const vis = (o) => Math.abs(o.x - cam.x) < hw + o.body.rad && Math.abs(o.y - cam.y) < hh + o.body.rad;
      let k = 0;
      for (const o of orgs) {
        if (!vis(o)) continue;
        const cs = Math.cos(o.ang), sn = Math.sin(o.ang);
        const base = hsl(o.genome.h, 0.75, 0.55);
        const fl = o.flash, rad = o.rad > 0 ? 0.5 + 0.5 * Math.sin(t * 8 + o.id) : 0;
        for (let ci = 0; ci < o.body.cells.length; ci++) {
          const c = o.body.cells[ci];
          const tc = U.TYPES[c.t].col;
          const wob = 0.7;
          const x = o.x + c.x * cs - c.y * sn + Math.sin(t * 1.3 + o.phase + ci * 1.7) * wob;
          const y = o.y + c.x * sn + c.y * cs + Math.cos(t * 1.1 + o.phase * 1.3 + ci) * wob;
          let r = tc[0] * 0.62 + base[0] * 0.38, g = tc[1] * 0.62 + base[1] * 0.38, b = tc[2] * 0.62 + base[2] * 0.38;
          r += (1.0 - r) * fl * 0.7; g *= 1 - fl * 0.5; b *= 1 - fl * 0.4;
          if (rad) { r += 0.3 * rad; b += 0.5 * rad; }
          const j = k * 12;
          I[j] = x; I[j + 1] = y; I[j + 2] = CR * (1 + 0.04 * Math.sin(t * 2 + ci + o.phase)); I[j + 3] = 0;
          I[j + 4] = r; I[j + 5] = g; I[j + 6] = b; I[j + 7] = 0;
          I[j + 8] = 0; I[j + 9] = 0; I[j + 10] = 0; I[j + 11] = 0;
          k++;
        }
      }
      const nField = k;

      // --- 1. Hintergrund
      const S = this.targets.scene;
      gl.bindFramebuffer(gl.FRAMEBUFFER, S.fb);
      gl.viewport(0, 0, S.w, S.h);
      gl.disable(gl.BLEND);
      gl.bindVertexArray(this.emptyVao);
      gl.useProgram(P.bg.p);
      setCam(P.bg, S.w, S.h);
      gl.uniform2f(P.bg.u.uSun, world.sun.x, world.sun.y);
      gl.uniform1f(P.bg.u.uLight, world.params.light);
      gl.uniform1f(P.bg.u.uDish, C.DISH_R);
      gl.uniform1f(P.bg.u.uZoom, cam.zoom);
      gl.drawArrays(gl.TRIANGLES, 0, 3);

      // --- 2. Nährstoffe (additiv)
      const N = world.nut;
      this.ensureGlow(N.n + this.sparks.length + 4);
      const G = this.glowData;
      let gn = 0;
      for (let i = 0; i < N.n; i++) {
        const x = N.x[i], y = N.y[i];
        if (Math.abs(x - cam.x) > hw || Math.abs(y - cam.y) > hh) continue;
        const tw = 0.75 + 0.25 * Math.sin(t * 3 + i * 1.7);
        const fade = Math.min(1, N.age[i] * 0.5) * Math.min(1, (110 - N.age[i]) * 0.2);
        const j = gn * 8;
        G[j] = x; G[j + 1] = y; G[j + 2] = Math.max(3.4, 2.2 / cam.zoom); G[j + 3] = tw * fade * 0.7;
        G[j + 4] = 1.0; G[j + 5] = 0.72; G[j + 6] = 0.32; G[j + 7] = 0;
        gn++;
      }
      // Lampe als leuchtender Punkt
      {
        const j = gn * 8;
        G[j] = world.sun.x; G[j + 1] = world.sun.y; G[j + 2] = Math.max(18, 10 / cam.zoom); G[j + 3] = 0.18 * world.params.light;
        G[j + 4] = 1.0; G[j + 5] = 0.85; G[j + 6] = 0.55; G[j + 7] = 0;
        gn++;
      }
      const nNut = gn;
      // Funken
      for (let i = this.sparks.length - 1; i >= 0; i--) {
        const s = this.sparks[i];
        s.life -= dt;
        if (s.life <= 0) { this.sparks.splice(i, 1); continue; }
        s.x += s.vx * dt; s.y += s.vy * dt;
        s.vx *= Math.exp(-2.5 * dt); s.vy *= Math.exp(-2.5 * dt);
      }
      for (const s of this.sparks) {
        const j = gn * 8, a = s.life / s.max;
        G[j] = s.x; G[j + 1] = s.y;
        G[j + 2] = s.kind === 1 ? s.size * (1 + (1 - a) * s.grow) : s.size;
        G[j + 3] = s.kind === 1 ? a * a : a;
        G[j + 4] = s.col[0] * 2; G[j + 5] = s.col[1] * 2; G[j + 6] = s.col[2] * 2; G[j + 7] = s.kind;
        gn++;
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, this.glowBuf);
      gl.bufferData(gl.ARRAY_BUFFER, G.subarray(0, gn * 8), gl.DYNAMIC_DRAW);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.useProgram(P.glow.p);
      setCam(P.glow, S.w, S.h);
      gl.bindVertexArray(this.glowVao);
      if (nNut) gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, nNut);

      // --- 3. Membranfeld in halber Auflösung
      const F = this.targets.field;
      gl.bindFramebuffer(gl.FRAMEBUFFER, F.fb);
      gl.viewport(0, 0, F.w, F.h);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.bindBuffer(gl.ARRAY_BUFFER, this.instBuf);
      gl.bufferData(gl.ARRAY_BUFFER, I.subarray(0, nField * 12), gl.DYNAMIC_DRAW);
      const fieldScale = this.float ? 1 : 2;
      if (nField) {
        gl.useProgram(P.field.p);
        setCam(P.field, F.w, F.h);
        gl.uniform1f(P.field.u.uSpread, 2.6);
        gl.bindVertexArray(this.instVao);
        if (!this.float) {
          // ohne Fließkommaziel das Feld halbieren, damit es nicht abschneidet
          gl.blendColor(0.5, 0.5, 0.5, 0.5);
          gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE);
        }
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, nField);
      }

      // --- 4. Körper auf die Szene
      gl.bindFramebuffer(gl.FRAMEBUFFER, S.fb);
      gl.viewport(0, 0, S.w, S.h);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      if (nField) {
        gl.useProgram(P.body.p);
        setCam(P.body, S.w, S.h);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, F.tex);
        gl.uniform1i(P.body.u.tField, 0);
        gl.uniform2f(P.body.u.uFieldRes, F.w, F.h);
        gl.uniform1f(P.body.u.uFieldScale, fieldScale);
        gl.uniform1f(P.body.u.uCellPx, CR * zoom * 0.5);
        gl.bindVertexArray(this.emptyVao);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      }

      // --- 5. Details: Geißeln und Stacheln zuerst, dann Organellen
      k = 0;
      const pushD = (x, y, size, rot, type, ph, act, p1, p2) => {
        const j = k * 12;
        I[j] = x; I[j + 1] = y; I[j + 2] = size; I[j + 3] = rot;
        I[j + 4] = 0; I[j + 5] = 0; I[j + 6] = 0; I[j + 7] = type;
        I[j + 8] = ph; I[j + 9] = act; I[j + 10] = p1; I[j + 11] = p2;
        k++;
      };
      this.ensureInst(nCells * 2 + orgs.length + 8);
      const detailOn = zoom > 0.28;
      for (const o of orgs) {
        if (!detailOn || !vis(o)) continue;
        const cs = Math.cos(o.ang), sn = Math.sin(o.ang);
        for (let ci = 0; ci < o.body.cells.length; ci++) {
          const c = o.body.cells[ci];
          if (c.t !== T.FLAG && c.t !== T.SPIKE) continue;
          const x = o.x + c.x * cs - c.y * sn, y = o.y + c.x * sn + c.y * cs;
          let a;
          if (c.dist < 1) a = o.ang + Math.PI; else {
            const oa = c.oa + o.ang;
            if (c.t === T.FLAG) {
              // nach außen, aber zum Heck geneigt
              const bx = Math.cos(oa) - Math.cos(o.ang) * 0.9, by = Math.sin(oa) - Math.sin(o.ang) * 0.9;
              a = Math.atan2(by, bx);
            } else a = oa;
          }
          const ex = x + Math.cos(a) * CR * 0.7, ey = y + Math.sin(a) * CR * 0.7;
          if (c.t === T.FLAG) pushD(ex, ey, 1.3, a, 10, o.phase + ci, o.thrust, CR * 4.4, 5);
          else pushD(ex, ey, CR * 0.55, a, 11, o.phase, 0, CR * 1.9, CR * 0.6);
        }
      }
      for (const o of orgs) {
        if (!detailOn || !vis(o)) continue;
        const cs = Math.cos(o.ang), sn = Math.sin(o.ang);
        let lx = Math.cos(o.ang), ly = Math.sin(o.ang);
        if (o.hasLook) {
          const dx = o.lookX - o.x, dy = o.lookY - o.y, d = Math.hypot(dx, dy) || 1;
          lx = dx / d; ly = dy / d;
        }
        for (let ci = 0; ci < o.body.cells.length; ci++) {
          const c = o.body.cells[ci];
          const x = o.x + c.x * cs - c.y * sn + Math.sin(t * 1.3 + o.phase + ci * 1.7) * 0.7;
          const y = o.y + c.x * sn + c.y * cs + Math.cos(t * 1.1 + o.phase * 1.3 + ci) * 0.7;
          const rot = c.dist < 1 ? o.ang : c.oa + o.ang;
          if (c.t === T.EYE) pushD(x, y, CR, 0, 3, o.phase + ci, 0, lx, ly);
          else if (c.t === T.MOUTH) pushD(x, y, CR, rot, 1, o.phase + ci, o.eatFx, 0, 0);
          else pushD(x, y, CR, rot, c.t, o.phase + ci * 2.3, 0, 0, 0);
          if (ci === 0 && c.t !== T.EYE && c.t !== T.MOUTH) pushD(x, y, CR, o.ang, 6, o.phase, 0, 0, 0);
        }
      }
      if (sel && sel.alive) pushD(sel.x, sel.y, sel.body.rad + 10, 0, 12, 0, 0, 0, 0);
      if (k) {
        gl.bufferData(gl.ARRAY_BUFFER, I.subarray(0, k * 12), gl.DYNAMIC_DRAW);
        gl.useProgram(P.detail.p);
        setCam(P.detail, S.w, S.h);
        gl.uniform1f(P.detail.u.uSpread, 1.0);
        gl.bindVertexArray(this.instVao);
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, k);
      }

      // --- 6. Funken obenauf
      if (gn > nNut) {
        gl.blendFunc(gl.ONE, gl.ONE);
        gl.useProgram(P.glow.p);
        setCam(P.glow, S.w, S.h);
        gl.bindVertexArray(this.glowVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, this.glowBuf);
        gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, gn - nNut);
      }

      // --- 7. Bloom
      gl.disable(gl.BLEND);
      gl.bindVertexArray(this.emptyVao);
      const B = this.targets.bloom;
      gl.bindFramebuffer(gl.FRAMEBUFFER, B[0].fb);
      gl.viewport(0, 0, B[0].w, B[0].h);
      gl.useProgram(P.bright.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, S.tex);
      gl.uniform1i(P.bright.u.tSrc, 0);
      gl.uniform1f(P.bright.u.uThresh, 0.55);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.useProgram(P.down.p);
      for (let i = 1; i < B.length; i++) {
        gl.bindFramebuffer(gl.FRAMEBUFFER, B[i].fb);
        gl.viewport(0, 0, B[i].w, B[i].h);
        gl.bindTexture(gl.TEXTURE_2D, B[i - 1].tex);
        gl.uniform1i(P.down.u.tSrc, 0);
        gl.uniform2f(P.down.u.uTexel, 1 / B[i - 1].w, 1 / B[i - 1].h);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      }
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.useProgram(P.up.p);
      for (let i = B.length - 1; i > 0; i--) {
        gl.bindFramebuffer(gl.FRAMEBUFFER, B[i - 1].fb);
        gl.viewport(0, 0, B[i - 1].w, B[i - 1].h);
        gl.bindTexture(gl.TEXTURE_2D, B[i].tex);
        gl.uniform1i(P.up.u.tSrc, 0);
        gl.uniform2f(P.up.u.uTexel, 1 / B[i].w, 1 / B[i].h);
        gl.uniform1f(P.up.u.uW, 0.9);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      }
      gl.disable(gl.BLEND);

      // --- 8. Abschluss
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, this.w, this.h);
      gl.useProgram(P.final.p);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, S.tex);
      gl.uniform1i(P.final.u.tScene, 0);
      gl.activeTexture(gl.TEXTURE1);
      gl.bindTexture(gl.TEXTURE_2D, B[0].tex);
      gl.uniform1i(P.final.u.tBloom, 1);
      gl.uniform2f(P.final.u.uRes, this.w, this.h);
      gl.uniform1f(P.final.u.uTime, t);
      gl.uniform1f(P.final.u.uBloom, 0.55);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.activeTexture(gl.TEXTURE0);
    }
  }

  U.Renderer = Renderer;
})();
