/* Programs that run on the graphics chip. All light is added up in linear values and turned into screen colours at the end. */
(function (root) {
'use strict';
const HEAD = `#version 300 es
precision highp float;precision highp int;precision highp sampler2DShadow;
layout(std140) uniform Frame{mat4 VP;vec4 eye,sun,sunC,top,low,amb,gnd,fog,cloud,cam;mat4 shA,shB;vec4 lp[4],ld[4],lc[4];};
// eye.w time | sun.w 1 by day, 0 by night | fog: thickness, height, wet, night | cloud: drift x, drift z, cover, base | cam: exposure, wide shadows on, cabin light, lamps on
`;
const LIGHT = `
uniform sampler2DShadow shadeA,shadeB;uniform sampler2D hillShade,cloudShade,noiseT;
vec3 screen(vec3 c){c*=cam.x;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}
vec3 haze(vec3 d){float s=max(0.,dot(d,sun.xyz));return low.rgb+sunC.rgb*(pow(s,6.)*.05+pow(s,60.)*.10)*sun.w;}
vec3 fogged(vec3 c,vec3 v){float d=length(v),h=v.y+eye.y,sea=smoothstep(.72,.97,cloud.z)*smoothstep(cloud.w+230.,cloud.w+420.,eye.y);
 if(sea>0.&&h<cloud.w+260.){vec2 p=eye.xz+v.xz*min(1.,(eye.y-cloud.w-200.)/max(1.,-v.y))-cloud.xy;float a=texture(noiseT,p/5200.).r*.5+texture(noiseT,p/1900.+.3).g*.32+texture(noiseT,p/620.).b*.18;c=mix(c,amb.rgb*(.75+.5*a)+sunC.rgb*(.10+.42*a),sea*smoothstep(cloud.w+260.,cloud.w+120.,h));}   // a closed layer of cloud seen from above
 float k=fog.x*d*.5*(exp(-max(eye.y,0.)/fog.y)+exp(-max(h,0.)/fog.y));return mix(haze(v/max(d,.01)),c,exp(-k));}
float soft(sampler2DShadow t,vec3 q,float r){if(any(lessThan(q.xy,vec2(.01)))||any(greaterThan(q.xy,vec2(.99)))||q.z>1.)return 1.;float s=0.;for(int i=0;i<4;i++)s+=texture(t,vec3(q.xy+(vec2(i&1,i>>1)*2.-1.)*r,q.z));return s*.25;}
float sunlit(vec3 v,vec3 w,vec3 n){
 float hs=texture(hillShade,(w.xz-vec2(3520.,4512.))/32832.+.5).r;float s=smoothstep(-6.,10.,w.y-hs);if(s<=0.)return 0.;
 s*=1.-.75*texture(cloudShade,(w.xz-cloud.xy+sun.xz/max(.15,sun.y)*max(0.,cloud.w-w.y))/28800.).r*step(w.y,cloud.w+200.);
 vec3 q=(shA*vec4(v+n*.02,1.)).xyz*.5+.5;q.z-=.0012;s*=soft(shadeA,q,.0009);
 if(cam.y>.5){q=(shB*vec4(v+n*.25,1.)).xyz*.5+.5;q.z-=.0007;s*=soft(shadeB,q,.0006);}
 return s;}
float lampK=1.;
vec3 lamps(vec3 v,vec3 n){vec3 c=vec3(0.);if(cam.w<.5)return c;for(int i=0;i<4;i++){if(lc[i].w<.5)continue;vec3 d=v-lp[i].xyz;float r=length(d);d/=r;float a=dot(d,ld[i].xyz);if(a<ld[i].w)continue;float k=smoothstep(ld[i].w,mix(ld[i].w,1.,.85),a);c+=lc[i].rgb*k*(.25+.75*max(0.,dot(n,-d)))/(r*r*.35+240.);}return c*lampK;}
vec3 lit(vec3 k,vec3 n,vec3 v,vec3 w,float gloss,float ao){
 vec3 e=v/max(length(v),.01);float s=sunlit(v,w,n),l=max(0.,dot(n,sun.xyz));
 vec3 c=k*(sunC.rgb*l*s+mix(gnd.rgb,amb.rgb,n.y*.5+.5)*ao+lamps(v,n));
 if(gloss>0.){vec3 r=reflect(e,n);float f=.04+.60*pow(1.-max(0.,-dot(e,n)),5.);c=mix(c,mix(gnd.rgb*.5,mix(low.rgb,top.rgb,max(0.,r.y)),smoothstep(-.12,.10,r.y)),f*gloss*ao);c+=sunC.rgb*s*gloss*(.35*pow(max(0.,dot(r,sun.xyz)),70.));}
 return c;}
vec4 nz(vec2 p){return texture(noiseT,p);}
`;
const GROUND = `
uniform highp sampler2D high;uniform sampler2D matA,matB;
const vec2 MID=vec2(3520.,4512.);
float node(ivec2 i){return texelFetch(high,clamp(i,ivec2(0),ivec2(1024)).yx,0).r;}
float ground(vec2 p){vec2 q=(p-MID)/32.+512.,f=fract(q);ivec2 i=ivec2(floor(q));float b=node(i+ivec2(1,0)),c=node(i+ivec2(0,1));return f.x+f.y<1.?(node(i)*(1.-f.x-f.y)+b*f.x+c*f.y):node(i+ivec2(1,1))*(f.x+f.y-1.)+c*(1.-f.x)+b*(1.-f.y);}
vec2 muv(vec2 p){return ((p-MID)/32.+512.5).yx/1025.;}
`;
const STRIPS = `
layout(std140) uniform Places{vec4 sa[8],sb[8],sc[8],ra[16],rb[16];};   // strips: place, direction | half length, half width, kind, - | colour. roads: ends | half width
`;
const GRASS = `
vec3 meadow(vec2 p,out float dry){vec4 a=texture(noiseT,p/2300.),b=texture(noiseT,p/310.+.37);dry=clamp(a.r*.75+b.g*.55-.18,0.,1.);return mix(vec3(.060,.100,.026),vec3(.150,.150,.058),dry)*(.86+.28*b.r);}
`;
const T_V = HEAD + GROUND + `
layout(location=0) in vec2 g;uniform vec4 lv;out vec3 v,w;
void main(){vec2 p=lv.xy+g*lv.z,o=abs(p-eye.xz)/(lv.z*lv.w*.5);float m=clamp((max(o.x,o.y)-.70)/.2,0.,1.);p-=mod(g,2.)*lv.z*m;w=vec3(p.x,ground(p),p.y);v=w-eye.xyz;gl_Position=VP*vec4(v,1.);}`;
const T_F = HEAD + LIGHT + GROUND + STRIPS + GRASS + `
in vec3 v,w;out vec4 o;uniform float far3;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
void main(){
 float d=length(v);vec2 p=w.xz;vec4 A=texture(matA,muv(p)),B=texture(matB,muv(p));vec3 n;n.xz=(A.xy*255.-128.)/127.;n.y=sqrt(max(.05,1.-dot(n.xz,n.xz)));
 vec4 n1=texture(noiseT,p/47.),n2=texture(noiseT,p/6.3),n3=texture(noiseT,p/1.15),n0=texture(noiseT,p/190.);
 float near=exp(-d/60.),mid=exp(-d/500.),deep=(A.z*255.-128.)/16.+(n1.r-.5)*.35;
 if(deep<0.&&n.y>.93){                                    // water
  float t=eye.w*.02;vec2 r=(texture(noiseT,p/23.+t).rg+texture(noiseT,p.yx/9.1-t*1.7).gb-1.)*(.10+.10*fog.z)+(texture(noiseT,p/140.+t*.3).rg-.5)*.05;n=normalize(vec3(r.x,1.,r.y));vec3 e=v/d,q=reflect(e,n);q.y=abs(q.y);float f=.03+.97*pow(1.-max(0.,dot(-e,n)),5.);float s=sunlit(v,w,vec3(0.,1.,0.));
  vec3 bed=mix(vec3(.10,.085,.05),vec3(.008,.030,.034),clamp(-deep*.9,0.,1.));vec3 c=bed*(amb.rgb+sunC.rgb*sun.y*s+lamps(v,n)*.5);c=mix(c,mix(low.rgb,top.rgb,pow(q.y,.6)),f);c+=sunC.rgb*s*pow(max(0.,dot(q,sun.xyz)),260.)*2.2;c=mix(c,vec3(.55)*(amb.rgb+sunC.rgb*.3*s),smoothstep(-.16,-.02,deep)*.35*n2.r);o=vec4(screen(fogged(c,v)),1.);return;}
 float dry;vec3 k=meadow(p,dry);float steep=1.-n.y,wood=B.x,rough=.9;
 if(B.z>.02){                                              // fields of the plain
  vec2 q=mat2(.92,.39,-.39,.92)*(p+(n0.rg-.5)*14.);vec2 cell=vec2(260.,170.);q.x+=130.*mod(floor(q.y/cell.y),2.);vec2 id=floor(q/cell),f=fract(q/cell);float r=h1(id),r2=h1(id+7.7);vec3 c=r<.28?vec3(.36,.27,.085):r<.46?vec3(.17,.115,.06):r<.70?vec3(.10,.17,.035):r<.82?vec3(.40,.36,.05):vec3(.15,.20,.06);
  vec2 dir=r2<.5?vec2(1.,0.):vec2(0.,1.);float row=dot(q,dir.yx);c*=.90+.16*n1.g+.12*sin(row*2.1)*exp(-d/140.)+.05*sin(row*.42);vec2 e=min(f,1.-f)*cell;float hedge=smoothstep(5.,2.,min(e.x,e.y)+4.*(n1.b-.5));c=mix(c,vec3(.045,.075,.02),hedge*.85);k=mix(k,c*.85,smoothstep(.3,.7,B.z));}
 float grain=(n1.r-.5)*.30*mid+(n2.g-.5)*.42*exp(-d/170.)+(n3.r-.5)*.55*near;k*=1.+grain;
 float leaf=.55+.75*n1.g+.35*(n0.b-.5);vec3 forest=vec3(.030,.052,.017)*leaf;k=mix(k,mix(mix(vec3(.052,.056,.024)*(1.+grain),forest,.35+.4*smoothstep(150.,900.,d)),forest,smoothstep(far3*.75,far3,d)),smoothstep(.15,.65,wood));if(wood>.3&&d>far3*.75)n=normalize(n+vec3(n1.r-.5,0.,n1.b-.5)*.55*wood);
 float alt=w.y+260.*(n0.r-.5)+90.*(n1.r-.5);k=mix(k,vec3(.120,.118,.058)*(1.+grain),smoothstep(1500.,1900.,alt)*.8);
 float rock=clamp(smoothstep(.22,.38,steep+.16*(n0.g-.5)+.10*(n1.g-.5))+smoothstep(1950.,2350.,alt)*.75,0.,1.);float bands=texture(noiseT,vec2(w.y/70.+n0.r*.6,n0.g*.2)).r;vec4 n4=texture(noiseT,vec2(w.x*.7+w.z*.7,w.y*1.4)/41.),n5=texture(noiseT,vec2(w.x*.6-w.z*.8,w.y*1.2)/170.);vec3 stone=mix(vec3(.055,.052,.050),vec3(.24,.225,.205),clamp(bands*.30+n4.r*.34+n5.g*.42-.02,0.,1.))*(1.+grain*.8);k=mix(k,stone,rock);
 float snow=smoothstep(2180.,2480.,alt+300.*(n.y-.86))*smoothstep(.46,.26,steep+.12*(n1.r-.5));k=mix(k,vec3(.80,.84,.90)*(1.+grain*.25),snow);float gloss=snow*.25;
 if(deep<1.4&&n.y>.93)k=mix(vec3(.30,.255,.17)*(1.+grain),k,smoothstep(.25,1.3,deep+.5*(n1.g-.5)));
 vec3 bump=vec3(n2.r-.5,0.,n2.b-.5)*.55*exp(-d/170.)+vec3(n3.g-.5,0.,n3.b-.5)*.6*near+vec3(n1.b-.5,0.,n1.r-.5)*.35*mid*(.4+rock*.8)+rock*(1.-snow*.7)*(vec3(n4.g-.5,n4.b-.5,n4.a-.5)*1.1*exp(-d/2500.)+vec3(n5.r-.5,0.,n5.b-.5)*.9*exp(-d/9000.));
 if(B.y>.02){for(int i=0;i<16;i++){float hw=rb[i].x;if(hw<=0.)break;vec2 a=ra[i].xy,b=ra[i].zw-a;float t=clamp(dot(p-a,b)/dot(b,b),0.,1.),e=length(p-a-b*t)+(n1.r-.5)*1.4;if(e<hw+1.5){vec3 c=vec3(.25,.205,.145)*(1.+grain);c=mix(c,k,.55*smoothstep(.55,.2,e)*step(0.,.6-e));k=mix(c,k,smoothstep(hw-.6,hw+.9,e));}}
  for(int i=0;i<8;i++){vec2 q=p-sa[i].xy;q=vec2(dot(q,sa[i].zw),dot(q,vec2(-sa[i].w,sa[i].z)));vec2 e=abs(q)-sb[i].xy;if(max(e.x-60.,e.y-14.)>0.)continue;float kind=sb[i].z,hard=step(kind,.5),edge=max(e.x,e.y)+(hard>.5?0.:(n1.r-.5)*3.5+(n2.r-.5)*1.6);vec3 c=sc[i].rgb;
   k=mix(k,mix(k,vec3(.125,.165,.045)*(1.+grain),.7),smoothstep(9.,5.,max(e.x-26.,e.y))*(1.-hard)*step(kind,1.5)); // mown edge
   if(kind<.5){c*=.85+.35*n1.g*.6+.25*n2.r;float cl=step(abs(q.y),.32)*step(fract(q.x/40.),.5)*step(e.x,-40.),bar=step(-28.,e.x)*step(e.x,-8.)*step(.42,fract(q.y/2.4))*step(e.y,-1.2),side=step(-.7,e.y)*step(e.y,-.3);c=mix(c,vec3(.72,.72,.69)*(.8+.3*n2.g),max(max(cl,bar),side)*.92);c=mix(c,vec3(.04),.5*exp(-pow((abs(q.y)-1.6)/1.1,2.))*exp(-pow((abs(q.x)-sb[i].x*.72)/90.,2.)));}
   else{if(kind<2.5)c=mix(c,k,.35);c*=1.+grain*1.25;float rut=exp(-pow((abs(q.y+(n0.r-.5)*2.)-1.15)/.32,2.));c*=1.-.26*rut*(kind>1.5?1.:.5);if(kind>3.5){float puddle=smoothstep(.60,.68,n1.g+.10*rut);c*=1.-.35*puddle;gloss=max(gloss,puddle*.9);}if(kind>.9&&kind<1.5)c*=.94+.10*step(.5,fract(q.y/6.));}
   float in_=1.-smoothstep(-1.2,hard>.5?-1.15:.8,edge);k=mix(k,c,in_);bump*=1.-in_*(hard>.5?.92:.35);rock*=1.-in_;}}
 k*=1.-.35*fog.z*(1.-snow);gloss=max(gloss,fog.z*.45*smoothstep(.5,.72,n1.b)*exp(-d/130.));n=normalize(n+bump);
 o=vec4(screen(fogged(lit(k,n,v,w,gloss,A.w),v)),1.);}`;
/* solid things. a: place, n: direction, c: colour and shine (250 and more: a window that is lit at night) */
const M_V = HEAD + `
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec4 c;uniform mat4 M;uniform float size;out vec3 v,m,l;out vec4 k;
void main(){l=a*size;v=(M*vec4(l,1.)).xyz;m=mat3(M)*n;k=vec4(c.rgb*c.rgb,c.a);gl_Position=VP*vec4(v,1.);}`;
const M_F = HEAD + LIGHT + `
in vec3 v,m,l;in vec4 k;out vec4 o;uniform float alpha,own,weave;uniform vec3 glow;
void main(){vec3 n=normalize(m);if(dot(n,v)>0.)n=-n;vec3 c=k.rgb;float g=k.a;vec3 w=v+eye.xyz;
 if(own<.5){vec4 q=texture(noiseT,vec2(w.x+w.z,w.y*1.7)/3.1);c*=.80+.40*q.r;}else{float q=texture(noiseT,l.xy*.9+l.z*.7).r;c*=.93+.14*q;}
 vec3 s;lampK=own>.5?.12:1.;if(g>.97&&own<.5){float on=fog.w*step(.32,fract(dot(floor(w.xz/7.),vec2(.37,.61))));s=lit(c,n,v,w,.8,1.)+on*vec3(1.,.55,.20)*.16;}else{s=lit(c,n,v,w,g,own>1.5?.55:1.);}
 s+=c*glow;o=vec4(screen(fogged(s,v)),alpha);}`;
const DEPTH_F = `#version 300 es
precision highp float;void main(){}`;
/* trees. i: place and size, j: kind, turn, tint */
const TREE_V = HEAD + `
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec4 c;layout(location=3) in vec4 i;layout(location=4) in vec3 j;uniform vec4 rng;out vec3 v,m;out vec4 k;
void main(){float s=i.w,t=j.y,q=cos(t),r=sin(t);vec3 p=vec3(q*a.x+r*a.z,a.y,-r*a.x+q*a.z)*s;m=vec3(q*n.x+r*n.z,n.y,-r*n.x+q*n.z);p.x+=a.y*a.y*s*rng.z*sin(eye.w*1.7+i.x*.13+i.z*.17);v=p+i.xyz-eye.xyz;if(length(i.xz-eye.xz)>rng.y)v=vec3(0.,1e6,0.);k=vec4(c.rgb*c.rgb*j.z,c.a);gl_Position=(rng.w>.5?shB:VP)*vec4(v,1.);}`;
const TREE_F = HEAD + LIGHT + `
in vec3 v,m;in vec4 k;out vec4 o;
void main(){vec3 n=normalize(m),e=normalize(v);vec3 w=v+eye.xyz;vec4 q=texture(noiseT,vec2(w.x+w.z*.6,w.y+w.z*.5)/2.3),q2=texture(noiseT,vec2(w.x-w.z*.7,w.y*.9)/.8);float d=length(v);if(k.a>.5&&abs(dot(n,e))<.42*q.r+.10)discard;n=normalize(n+(vec3(q.r,q.g,q.b)-.5)*1.3*exp(-d/260.));
 vec3 c=k.rgb*(.62+.75*mix(.5,q2.g,exp(-d/70.))*.9+.25*q.b);float through=pow(max(0.,dot(e,sun.xyz)),3.)*.35;vec3 s=lit(c,n,v,w,0.,.55+.45*clamp(n.y*.6+.5,0.,1.))+c*sunC.rgb*through*sunlit(v,w,n)*k.a;o=vec4(screen(fogged(s,v)),1.);}`;
/* far trees: one flat picture each */
const CARD_V = HEAD + `
layout(location=3) in vec4 i;layout(location=4) in vec3 j;uniform vec4 rng;out vec2 uv;out vec3 v;out float tint;flat out vec3 side;
void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);vec3 c=i.xyz-eye.xyz;float d=length(c.xz),keep=fract(j.y*7.3+j.z*3.1);vec3 r=normalize(vec3(-c.z,0.,c.x));side=r;float s=i.w;v=c+r*(q.x-.5)*s*1.0+vec3(0.,q.y*s,0.);uv=vec2((q.x+j.x)*.5,q.y);tint=j.z;if(d<rng.x||d>rng.y*(.55+.45*keep))v=vec3(0.,1e6,0.);gl_Position=VP*vec4(v,1.);}`;
const CARD_F = HEAD + LIGHT + `
in vec2 uv;in vec3 v;in float tint;flat in vec3 side;out vec4 o;uniform sampler2D card;
void main(){vec4 t=texture(card,uv);if(t.a<.42)discard;vec2 q=vec2(fract(uv.x*2.)*2.-1.,uv.y*2.-1.);vec3 e=normalize(v),n=normalize(side*q.x*.9+vec3(0.,.45+.35*q.y,0.)-vec3(e.x,0.,e.z)*.6);vec3 c=t.rgb/max(t.a,.01);c=c*c*tint;o=vec4(screen(fogged(lit(c,n,v,v+eye.xyz,0.,.50+.45*uv.y),v)),1.);}`;
const BLADE_V = HEAD + GROUND + STRIPS + GRASS.replace('meadow(', 'meadow(') .replace('vec3 meadow', 'uniform sampler2D noiseT;vec3 meadow') + `
layout(location=0) in vec3 a;layout(location=3) in vec4 i;uniform vec4 rng;out vec3 v,k;out float up;
void main(){float R=rng.y;vec2 p=mod(i.xy-eye.xz,2.*R)-R+eye.xz;float d=length(p-eye.xz);vec4 A=textureLod(matA,muv(p),0.),B=textureLod(matB,muv(p),0.);float s=(.22+.5*i.w*i.w)*(1.-smoothstep(R*.6,R,d)),y=ground(p);if(A.z<.53||y>1950.||dot(A.xy-.5,A.xy-.5)>.09)s=0.;s*=1.-.7*smoothstep(.2,.6,B.x);
 if(B.y>.01)for(int q=0;q<8;q++){vec2 e=p-sa[q].xy;e=abs(vec2(dot(e,sa[q].zw),dot(e,vec2(-sa[q].w,sa[q].z))))-sb[q].xy;float m=max(e.x,e.y);if(m<0.)s*=sb[q].z>.9&&sb[q].z<1.2?.22:sb[q].z>1.2&&sb[q].z<2.5?.5:0.;else if(m<9.)s*=.45;}
 float t=i.z*6.283,q=cos(t),r=sin(t);vec3 l=vec3(q*a.x+r*a.z,a.y,-r*a.x+q*a.z)*s;l.x+=a.y*a.y*s*rng.z*(sin(eye.w*2.6+p.x*.4+p.y*.3)+.6);v=vec3(p.x,y,p.y)+l-eye.xyz;if(s<.02)v=vec3(0.,1e6,0.);float dry;k=meadow(p,dry)*mix(.75,1.55,a.y)*(.8+.4*i.w);up=a.y;gl_Position=VP*vec4(v,1.);}`;
const BLADE_F = HEAD + LIGHT + `in vec3 v,k;in float up;out vec4 o;void main(){o=vec4(screen(fogged(lit(k,vec3(0.,1.,0.),v,v+eye.xyz,0.,.55+.45*up),v)),1.);}`;
const SKY_V = HEAD + `uniform vec3 R,U,F;out vec3 d;void main(){vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;d=F+q.x*R+q.y*U;gl_Position=vec4(q,1.,1.);}`;
const SKY_F = HEAD + LIGHT + `
in vec3 d;out vec4 o;uniform vec4 moon;uniform float over;
float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){vec3 e=normalize(d);float y=e.y,s=max(0.,dot(e,sun.xyz));vec3 c=mix(top.rgb,haze(e),exp(-max(0.,y)*4.2));c=mix(c,haze(e),smoothstep(.02,-.02,y));
 if(fog.w>.05&&y>0.){vec3 q=e*190.,i=floor(q),f=fract(q)-.5;float r=h1(i);if(r>.982){vec3 a=vec3(h1(i+3.),h1(i+5.),h1(i+9.))-.5;float t=length(f-a*.5);c+=vec3(.9,.95,1.)*(.006+(r-.982)*9.*(r-.982)*60.)*9.*smoothstep(.30,.04,t)*fog.w*(1.-over)*smoothstep(0.,.25,y)*(.8+.2*sin(eye.w*3.+r*900.));}c+=vec3(.0030,.0036,.0052)*pow(max(0.,1.-abs(dot(e,vec3(.5,.45,-.74)))*2.2),2.)*nz(vec2(e.x+e.y,e.z-e.y)*.8).r*fog.w*(1.-over);}
 float m=dot(e,moon.xyz);c+=vec3(.85,.88,.95)*moon.w*(1.-over)*(smoothstep(.99994,.99997,m)*(.7+.5*nz(e.xy*60.).r)+.02*pow(max(0.,m),400.));
 c+=sunC.rgb*sun.w*(1.-over)*(smoothstep(.99995,.99999,s)*9.+pow(s,1400.)*1.3+pow(s,90.)*.07);
 if(y>.015&&cloud.z>.04){vec2 p=e.xz/(y+.12)*.10+cloud.xy*4e-6;float n=nz(p).r*.5+nz(p*2.3+.3).g*.3+nz(p*6.1).b*.2;c=mix(c,(amb.rgb*.8+sunC.rgb*(.12+.25*pow(s,8.))),smoothstep(.56,.80,n+.12*cloud.z)*.45*smoothstep(.015,.2,y)*min(1.,cloud.z*3.)*(1.-over));}
 c=mix(c,low.rgb*(1.05-.32*nz(e.xz/(max(y,.0)+.15)*.35+cloud.xy*2e-5).r),over*smoothstep(-.02,.06,y));o=vec4(screen(c),1.);}`;
/* clouds: soft balls, sorted from far to near */
const PUFF_V = HEAD + `
layout(location=3) in vec4 i;layout(location=4) in vec4 j;uniform vec3 R,U;out vec2 uv;out vec3 v;flat out vec4 q;out float fade;
void main(){vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;float t=j.w*6.283,a=cos(t),b=sin(t);uv=vec2(a*c.x-b*c.y,b*c.x+a*c.y);vec3 m=i.xyz-eye.xyz;float d=length(m);v=m+(R*c.x+U*c.y*.82)*i.w;fade=smoothstep(i.w*.45,i.w*1.5,d)*smoothstep(14000.,11000.,d);q=j;gl_Position=VP*vec4(v,1.);gl_Position.z=min(gl_Position.z,gl_Position.w*.99999);}`;
const PUFF_F = HEAD + LIGHT + `
in vec2 uv;in vec3 v;flat in vec4 q;in float fade;out vec4 o;uniform vec3 R,U;
void main(){float r=dot(uv,uv);if(r>1.)discard;vec4 n=nz(uv*.23+q.w*7.),n2=nz(uv*.61+q.w*3.);float a=smoothstep(1.,.25,r+(n.r-.5)*1.1+(n2.g-.5)*.5)*fade;if(a<.01)discard;vec3 e=normalize(v),s=normalize(q.xyz*1.1+(R*uv.x+U*uv.y)*.8+(n2.rgb-.5)*.7);float l=clamp(dot(s,sun.xyz)*.5+.5,0.,1.),under=clamp(q.y*.55+.5,0.,1.);
 vec3 c=amb.rgb*(.45+.55*under)+sunC.rgb*(.10+.42*l*l)*mix(.55,1.,under)*(1.-.35*cloud.z);c+=sunC.rgb*pow(max(0.,dot(e,sun.xyz)),8.)*.35*(1.-a);o=vec4(screen(fogged(c,v)),a*.86);}`;
/* small bright points, dust and rain */
const DOT_V = HEAD + `layout(location=0) in vec4 a;layout(location=1) in vec4 c;uniform float px;out vec4 k;void main(){vec3 v=a.xyz-eye.xyz;k=c;float d=length(v);gl_Position=VP*vec4(v,1.);gl_PointSize=clamp(a.w*px/max(d,1.),3.2,150.);k.a*=exp(-fog.x*d*.6);gl_Position.z-=.0004*gl_Position.w;}`;
const DOT_F = `#version 300 es
precision highp float;in vec4 k;out vec4 o;void main(){float r=length(gl_PointCoord-.5)*2.;float a=exp(-r*r*18.)+.22*exp(-r*r*4.)-.004;if(a<=0.)discard;o=vec4(k.rgb+vec3(.6)*exp(-r*r*30.),a*k.a);}`;
const RAW_V = HEAD + `layout(location=0) in vec3 a;layout(location=1) in vec4 c;layout(location=2) in vec2 t;out vec4 k;out vec3 v;out vec2 uv;void main(){v=a;k=c;uv=t;gl_Position=VP*vec4(a,1.);}`;
const RAW_F = HEAD + LIGHT + `in vec4 k;in vec3 v;in vec2 uv;out vec4 o;void main(){float r=dot(uv,uv);if(r>1.)discard;vec3 c=k.rgb*(amb.rgb+sunC.rgb*.5+lamps(v,vec3(0.,1.,0.)));o=vec4(screen(fogged(c,v)),k.a*(1.-r));}`;
/* instrument faces and screens: a picture that also shines by itself */
const FACE_V = HEAD + `layout(location=0) in vec3 a;layout(location=1) in vec2 t;layout(location=2) in vec3 n;uniform mat4 M;out vec2 uv;out vec3 v,m;void main(){v=(M*vec4(a,1.)).xyz;uv=t;m=mat3(M)*n;gl_Position=VP*vec4(v,1.);}`;
const FACE_F = HEAD + LIGHT + `in vec2 uv;in vec3 v,m;out vec4 o;uniform sampler2D card;uniform vec3 glow;uniform vec4 flat_;
void main(){vec4 t=flat_.a>0.?vec4(flat_.rgb,1.):texture(card,uv);if(t.a<.05)discard;vec3 c=pow(t.rgb/max(t.a,.01),vec3(2.2));vec3 s=lit(c,normalize(m),v,v+eye.xyz,0.,.7)+c*glow;o=vec4(screen(s),t.a);}`;
const BAKE_V = `#version 300 es
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec4 c;uniform float kind;out vec4 k;out vec3 m;void main(){k=vec4(c.rgb*c.rgb,c.a);m=n;gl_Position=vec4(a.x*1.98*.5+kind-.5,a.y*1.98-.99,-a.z*.4,1.);}`;
const BAKE_F = `#version 300 es
precision highp float;in vec4 k;in vec3 m;out vec4 o;float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}void main(){float q=h(floor(gl_FragCoord.xy/3.));if(k.a>.5&&abs(m.z)<.5*q)discard;o=vec4(sqrt(k.rgb*(.7+.6*q)*(.75+.4*m.y)),1.);}`;
root.X1Shaders = {T_V, T_F, M_V, M_F, DEPTH_F, TREE_V, TREE_F, CARD_V, CARD_F, BLADE_V, BLADE_F, SKY_V, SKY_F, PUFF_V, PUFF_F, DOT_V, DOT_F, RAW_V, RAW_F, FACE_V, FACE_F, BAKE_V, BAKE_F};
})(window);
