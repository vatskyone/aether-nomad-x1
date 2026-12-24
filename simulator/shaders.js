/* Programs that run on the graphics chip. All light is added up in linear values and turned into screen colours at the end. */
(function (root) {
'use strict';
const HEAD = `#version 300 es
precision highp float;precision highp int;precision highp sampler2DShadow;
layout(std140) uniform Frame{mat4 VP;vec4 eye,sun,sunC,top,low,amb,gnd,fog,cloud,cam;mat4 shA,shB;vec4 lp[4],ld[4],lc[4];};
// eye.w time | sun.w 1 by day, 0 by night | fog: thickness, height, wet, night | cloud: drift x, drift z, cover, base | cam: exposure, wide shadows on, cabin light, lamps on
// amb.w snow on the ground | gnd.w snow blowing along the ground, sunC.w how far it has blown, top.w direction of the wind
`;
const LIGHT = `
uniform sampler2DShadow shadeA,shadeB;uniform sampler2D hillShade,cloudShade,noiseT;
vec3 screen(vec3 c){c*=cam.x;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}
vec3 haze(vec3 d){float s=max(0.,dot(d,sun.xyz));return low.rgb+sunC.rgb*(pow(s,6.)*.05+pow(s,60.)*.10)*sun.w;}
vec3 fogged(vec3 c,vec3 v){float d=length(v),h=v.y+eye.y,sea=smoothstep(.72,.97,cloud.z)*smoothstep(cloud.w+230.,cloud.w+420.,eye.y)*smoothstep(15000.,24000.,d);
 if(sea>0.&&h<cloud.w+260.){vec2 p=eye.xz+v.xz*min(1.,(eye.y-cloud.w-200.)/max(1.,-v.y))-cloud.xy;float a=texture(noiseT,p/5200.).r*.5+texture(noiseT,p/1900.+.3).g*.32+texture(noiseT,p/620.).b*.18;c=mix(c,amb.rgb*(.75+.5*a)+sunC.rgb*(.10+.42*a),sea*smoothstep(cloud.w+260.,cloud.w+120.,h));}   // a closed layer of cloud seen from above
 float k=fog.x*d*.5*(exp(-max(eye.y,0.)/fog.y)+exp(-max(h,0.)/fog.y));return mix(haze(v/max(d,.01)),c,exp(-k*vec3(.72,1.,1.42)));}
float soft(sampler2DShadow t,vec3 q,float r){if(any(lessThan(q.xy,vec2(.01)))||any(greaterThan(q.xy,vec2(.99)))||q.z>1.)return 1.;float s=0.;for(int i=0;i<4;i++)s+=texture(t,vec3(q.xy+(vec2(i&1,i>>1)*2.-1.)*r,q.z));return s*.25;}
float sunlit(vec3 v,vec3 w,vec3 n){
 float hs=texture(hillShade,(w.xz-vec2(3520.,4512.))/32832.+.5).r;float s=smoothstep(-6.,10.,w.y-hs);if(s<=0.)return 0.;
 s*=1.-.78*step(.021,cloud.z)*smoothstep(.12,.75,(texture(cloudShade,(w.xz-cloud.xy+sun.xz/max(.15,sun.y)*max(0.,cloud.w-w.y))/28800.).r-1.+cloud.z*1.3)/.34)*step(w.y,cloud.w+200.);
 vec3 q=(shA*vec4(v+n*.02,1.)).xyz*.5+.5;q.z-=.0012;s*=soft(shadeA,q,.0009);
 if(cam.y>.5){q=(shB*vec4(v+n*.25,1.)).xyz*.5+.5;q.z-=.0007;s*=soft(shadeB,q,.0006);}
 return s;}
float lampK=1.;
vec3 lamps(vec3 v,vec3 n){vec3 c=vec3(0.);if(cam.w<.5)return c;for(int i=0;i<4;i++){if(lc[i].w<.5)continue;vec3 d=v-lp[i].xyz;float r=length(d);d/=r;float a=dot(d,ld[i].xyz);if(a<ld[i].w)continue;float k=smoothstep(ld[i].w,mix(ld[i].w,1.,.85),a);c+=lc[i].rgb*k*(.25+.75*max(0.,dot(n,-d)))/(r*r*.35+240.);}return c*lampK;}
vec3 lit(vec3 k,vec3 n,vec3 v,vec3 w,float gloss,float ao){
 vec3 e=v/max(length(v),.01);float l=max(0.,dot(n,sun.xyz)),s=l>0.?sunlit(v,w,n):0.;
 vec3 c=k*(sunC.rgb*l*s+mix(gnd.rgb,amb.rgb,n.y*.5+.5)*ao+lamps(v,n));
 if(gloss>0.){vec3 r=reflect(e,n);float f=.04+.60*pow(1.-max(0.,-dot(e,n)),5.);c=mix(c,mix(gnd.rgb*.5,mix(low.rgb,top.rgb,max(0.,r.y)),smoothstep(-.12,.10,r.y)),f*gloss*ao);c+=sunC.rgb*s*gloss*(.35*pow(max(0.,dot(r,sun.xyz)),70.));}
 return c;}
vec4 nz(vec2 p){return texture(noiseT,p);}
`;
const GROUND = `
uniform highp sampler2D high;uniform sampler2D matA,matB,rockT;
const vec2 MID=vec2(3520.,4512.);
float node(ivec2 i){i=abs(i)%2048;return texelFetch(high,(1024-abs(1024-i)).yx,0).r;}      // beyond the border: the mirror image
float ground(vec2 p){vec2 q=(p-MID)/32.+512.,f=fract(q);ivec2 i=ivec2(floor(q));float b=node(i+ivec2(1,0)),c=node(i+ivec2(0,1));return f.x+f.y<1.?(node(i)*(1.-f.x-f.y)+b*f.x+c*f.y):node(i+ivec2(1,1))*(f.x+f.y-1.)+c*(1.-f.x)+b*(1.-f.y);}
vec2 muv(vec2 p){return ((p-MID)/32.+512.5).yx/1025.;}
// rock that stands out of steep ground; the same sum as in terrain.js, so that the wheels touch what you see
float crag(vec2 p,float c){vec2 n=(textureLod(matA,muv(p),0.).xy*255.-128.)/127.;float m=smoothstep(.10,.30,1.-sqrt(max(.05,1.-dot(n,n))));if(m<=0.)return 0.;float l=log2(c);return m*(44.*(textureLod(rockT,p.yx/620.,max(3.,l-.28)).b-.5)+11.*(textureLod(rockT,p.yx/170.,max(5.,l+1.59)).b-.5));}
`;
const STRIPS = `
layout(std140) uniform Places{vec4 sa[8],sb[8],sc[8],ra[16],rb[16];};   // strips: place, direction | half length, half width, kind, - | colour. roads: ends | half width
`;
const GRASS = `
vec3 meadow(vec2 p,out float dry){vec4 a=texture(noiseT,p/2300.),b=texture(noiseT,p/310.+.37);dry=clamp(a.r*.75+b.g*.55-.18,0.,1.);return mix(vec3(.080,.122,.036),vec3(.165,.160,.066),dry)*(.86+.28*b.r);}
`;
const T_V = HEAD + GROUND + `
layout(location=0) in vec2 g;uniform vec4 lv;out vec3 v,w;
void main(){vec2 p=lv.xy+g*lv.z,o=abs(p-eye.xz)/(lv.z*lv.w*.5);float m=clamp((max(o.x,o.y)-.70)/.2,0.,1.);p-=mod(g,2.)*lv.z*m;w=vec3(p.x,ground(p)+crag(p,lv.z),p.y);v=w-eye.xyz;gl_Position=VP*vec4(v,1.);}`;
const T_F = HEAD + LIGHT + GROUND + STRIPS + GRASS + `
in vec3 v,w;out vec4 o;uniform float far3;
uniform mediump sampler2DArray photoT;uniform sampler2D trackT;uniform vec4 marks;   // what the wheels pressed into the ground: middle, on
// a real photo of the ground. Two copies, shifted by an amount that changes from place to place, so that the repeat is not seen. 1 means no change
// fine: the sharper but slower way to read a picture at a slant, for high detail only
uniform float fine;
float size_(vec2 gx,vec2 gy){return .5*log2(max(max(dot(gx,gx),dot(gy,gy)),1e-12));}
vec4 tap(sampler2D t,vec2 q,vec2 gx,vec2 gy,float bits){return fine>.5?textureGrad(t,q,gx,gy):textureLod(t,q,size_(gx,gy)+bits);}
vec3 shot(vec3 q,vec2 gx,vec2 gy,float lod){return fine>.5?textureGrad(photoT,q,gx,gy).rgb:textureLod(photoT,q,lod).rgb;}
vec3 pic(float l,vec2 q,vec2 gx,vec2 gy,float pick){float i=floor(pick*7.),f=smoothstep(.40,.60,pick*7.-i),lod=size_(gx,gy)+10.;vec2 a=sin(vec2(3.1,7.3)*i+l)*.5;vec3 c=f<.99?shot(vec3(q+a,l),gx,gy,lod):vec3(0.);if(f>.01)c=mix(c,shot(vec3(q+sin(vec2(3.1,7.3)*(i+1.)+l)*.5,l),gx,gy,lod),f);c*=2.;return c*c;}
vec3 pics(float l,vec2 p,float size,vec2 px,vec2 pz,float pick){return pic(l,p/size,px/size,pz/size,pick);}
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
void main(){
 float d=length(v);vec2 p=w.xz;vec4 A=texture(matA,muv(p)),B=texture(matB,muv(p));vec3 n;n.xz=(A.xy*255.-128.)/127.*(1.-2.*mod(floor(muv(p).yx),2.));n.y=sqrt(max(.05,1.-dot(n.xz,n.xz)));float steep=1.-n.y;
 vec2 px=dFdx(p),pz=dFdy(p);vec4 n1=texture(noiseT,p/47.),n2=vec4(.5),n3=vec4(.5),n0=texture(noiseT,p/190.);
 float pick=n0.b;vec3 lawn=vec3(1.),pebble=vec3(1.),far_=vec3(1.);   // fine detail is looked up only where it can be seen
 float roadE=1e3,roadW=0.;if(B.y>.02)for(int i=0;i<16;i++){float hw=rb[i].x;if(hw<=0.)break;vec2 a=p-ra[i].xy,b=ra[i].zw-ra[i].xy;a-=b*clamp(dot(a,b)/dot(b,b),0.,1.);float e=dot(a,a);if(e<roadE*roadE){roadE=sqrt(e);roadW=hw;}}roadE+=(n1.r-.5)*1.4;bool road=roadE<roadW+1.5;
 if(d<700.){n2=tap(noiseT,p/6.3,px/6.3,pz/6.3,8.);if(d<160.)n3=tap(noiseT,p/1.15,px/1.15,pz/1.15,8.);if(d<320.&&steep<.36)lawn=mix(vec3(1.),pics(2.,p,3.1,px,pz,pick),exp(-d/130.));if(d<360.&&(steep>.12||road||w.y>1700.))pebble=mix(vec3(1.),pics(4.,p,3.4,px,pz,pick),exp(-d/150.));}
 if(d>60.&&steep<.36)far_=mix(vec3(1.),pics(8.,p,96.,px,pz,n0.g),smoothstep(60.,300.,d)*.75);
 float near=exp(-d/60.),mid=exp(-d/500.),deep=(A.z*255.-128.)/16.+(n1.r-.5)*.35;
 if(deep<0.&&n.y>.93){                                    // water
  // high lakes are turquoise: ground rock from the ice floats in them
  float t=eye.w*.02;vec2 r=(texture(noiseT,p/23.+t).rg+texture(noiseT,p.yx/9.1-t*1.7).gb-1.)*(.10+.10*fog.z)+(texture(noiseT,p/140.+t*.3).rg-.5)*.05;n=normalize(vec3(r.x,1.,r.y));vec3 e=v/d,q=reflect(e,n);q.y=abs(q.y);float f=.03+.97*pow(1.-max(0.,dot(-e,n)),5.);float s=sunlit(v,w,vec3(0.,1.,0.));
  float ice=smoothstep(300.,1200.,w.y),far2=clamp(-deep/7.,0.,1.);vec3 bed=mix(vec3(.10,.085,.05),mix(vec3(.010,.040,.042),vec3(.006,.026,.034),far2),clamp(-deep*.9,0.,1.));bed=mix(bed,mix(mix(vec3(.30,.31,.25),vec3(.10,.42,.38),smoothstep(0.,.18,far2)),vec3(.012,.225,.255),smoothstep(.12,1.,far2)),ice);vec3 c=bed*(amb.rgb+sunC.rgb*sun.y*s+lamps(v,n)*.5);c=mix(c,mix(low.rgb,top.rgb,pow(q.y,.6)),f);c+=sunC.rgb*s*pow(max(0.,dot(q,sun.xyz)),260.)*2.2;c=mix(c,vec3(.55)*(amb.rgb+sunC.rgb*.3*s),max(smoothstep(-.16,-.02,deep)*.35*n2.r,smoothstep(.0012,.02,steep)*smoothstep(.30,.75,n1.g*.5+n2.r*.6)*.9));o=vec4(screen(fogged(c,v)),1.);return;}
 float dry;vec3 k=meadow(p,dry);float wood=B.x,rough=.9;vec4 R1=vec4(.5),R2=R1;{float m=smoothstep(.10,.30,steep);if(m>.01){R1=tap(rockT,p.yx/620.,px.yx/620.,pz.yx/620.,9.);R2=tap(rockT,p.yx/170.,px.yx/170.,pz.yx/170.,9.);vec2 e=-n.xz/n.y+m*((R1.xy-.5)*3.69+(R2.xy-.5)*3.36);n=normalize(vec3(-e.x,1.,-e.y));}}
 if(B.z>.02&&w.y<400.){                                              // fields of the plain
  vec2 q=mat2(.92,.39,-.39,.92)*(p+(n0.rg-.5)*14.);vec2 cell=vec2(260.,170.);q.x+=130.*mod(floor(q.y/cell.y),2.);vec2 id=floor(q/cell),f=fract(q/cell);float r=h1(id),r2=h1(id+7.7);vec3 c=r<.28?vec3(.36,.27,.085):r<.46?vec3(.17,.115,.06):r<.70?vec3(.10,.17,.035):r<.82?vec3(.40,.36,.05):vec3(.15,.20,.06);
  vec2 dir=r2<.5?vec2(1.,0.):vec2(0.,1.);float row=dot(q,dir.yx);c*=.90+.16*n1.g+.12*sin(row*2.1)*exp(-d/140.)+.05*sin(row*.42);vec2 e=min(f,1.-f)*cell;float hedge=smoothstep(5.,2.,min(e.x,e.y)+4.*(n1.b-.5));c=mix(c,vec3(.045,.075,.02),hedge*.85);k=mix(k,c*.85,smoothstep(.3,.7,B.z));}
 float soft_=(n1.r-.5)*.30*mid+(n2.g-.5)*.24*exp(-d/170.),grain=soft_,grit=soft_+(n3.r-.5)*.12*near;k*=(1.+grain)*mix(vec3(1.),lawn,.85)*far_;
 float leaf=.55+.75*n1.g+.35*(n0.b-.5);vec3 forest=vec3(.030,.052,.017)*leaf;k=mix(k,mix(mix(vec3(.060,.050,.026)*(1.+grain)*(d<300.?mix(pics(3.,p,2.6,px,pz,pick),vec3(1.),smoothstep(120.,300.,d)):vec3(1.)),forest,.35+.4*smoothstep(150.,900.,d)),forest,smoothstep(far3*.75,far3,d)),smoothstep(.15,.65,wood));if(wood>.3&&d>far3*.75)n=normalize(n+vec3(n1.r-.5,0.,n1.b-.5)*.55*wood);
 float alt=w.y+260.*(n0.r-.5)+90.*(n1.r-.5);k=mix(k,vec3(.120,.118,.058)*(1.+grain)*lawn*far_,smoothstep(1500.,1900.,alt)*.8);
 float slope=smoothstep(.045,.16,steep+.05*(n1.g-.5))*(1.-smoothstep(.5,.8,wood));if(slope>.03&&steep<.40)k=mix(k,vec3(.125,.120,.062)*pics(7.,p,72.,px,pz,n0.a),slope*.85);   // grass between stones, from the air
 float steep2=1.-n.y,rock=clamp(smoothstep(.17,.33,steep+.16*(n0.g-.5)+.12*(n1.g-.5)+.18*(steep2-steep)+.10*(R2.b-.5))+smoothstep(1950.,2350.,alt)*.75,0.,1.);
 if(rock>.004){float layer=w.y+30.*(n0.r-.5)+9.*(R1.b-.5),band=.5+.5*sin(layer*.21+3.*sin(layer*.047));
  // photos of cliffs, thrown on from the side and from above, close up and on a large scale
  vec3 a=pow(abs(n),vec3(7.));a/=a.x+a.y+a.z;vec3 vx=dFdx(w),vz=dFdy(w),face=vec3(0.),big=vec3(0.);float sum=0.;float close_=exp(-d/420.);
  for(int i=0;i<3;i++){float z=i==0?a.x:i==1?a.y:a.z;if(z<.22)continue;sum+=z;vec2 q=i==0?w.zy:i==1?w.xz:w.xy,gx=i==0?vx.zy:i==1?vx.xz:vx.xy,gy=i==0?vz.zy:i==1?vz.xz:vz.xy;big+=z*pics(1.,q,130.,gx,gy,n0.r);if(close_>.05)face+=z*pics(0.,q,21.,gx,gy,n0.b);}
  big/=sum;face=close_>.05?mix(vec3(1.),face/sum,close_):vec3(1.);
  vec3 stone=mix(vec3(.105,.100,.097),vec3(.235,.220,.200),clamp(.34*R1.b+.40*R2.b+.18*band*smoothstep(.2,.5,steep2)+.30*(n0.b-.5)+.10,0.,1.))*mix(vec3(1.),big,.80)*face;stone=mix(stone,stone*vec3(1.13,.97,.80),smoothstep(.5,.75,n0.a));
  stone*=mix(1.,.42+1.12*R2.a,.85)*mix(1.,.55+.88*R1.a,.8)*(1.+soft_*.8);float scree=smoothstep(.62,.38,steep2)*smoothstep(.55,.30,R2.b);stone=mix(stone,vec3(.185,.175,.160)*pebble*(1.+grit)*(.8+.4*n1.r),scree*.7);k=mix(k,stone,rock);}
 float snow=smoothstep(2180.,2480.,alt+300.*(n.y-.86))*smoothstep(.50,.30,steep2+.12*(n1.r-.5)-.16*(R2.b-.5)-.10*(R1.b-.5));k=mix(k,vec3(.54,.58,.65)*(1.+grain*.35+.10*(n0.g-.5)),snow);float gloss=snow*.25,ploughed=0.,loose=.16*smoothstep(.30,.12,steep);
 if(B.z>.02&&w.y>1200.){float z=smoothstep(.36,.60,B.z+(1.-B.z)*(1.4*(n1.r-.5)+.7*(n0.g-.5)))*smoothstep(.52,.36,steep2);float comb=smoothstep(.75,.95,B.z);k=mix(k,vec3(.54,.58,.65)*mix(1.+.10*(n1.r-.5),.86-.09*step(.5,fract(dot(p,vec2(.7071,-.7071))/6.))*exp(-d/900.),comb),z);snow=max(snow,z);gloss=max(gloss,z*.2);}
 if(B.w>.03&&d<9000.){float m=B.w+.55*(n1.g-.5)*(1.-.5*B.w)+.16*(n2.r-.5);float bedk=smoothstep(.16,.34,m)*(1.-snow*.6);k=mix(k,vec3(.235,.225,.205)*(1.+grit)*(.75+.5*n1.r),bedk*.85);float wet=smoothstep(.36,.50,m);k=mix(k,mix(vec3(.05,.10,.10),vec3(.62,.68,.70),smoothstep(.06,.28,steep)*(.45+.55*n2.g)),wet);gloss=max(gloss,wet*.6);}
 if(deep<1.4&&n.y>.93)k=mix(vec3(.30,.255,.17)*(1.+grit),k,smoothstep(.25,1.3,deep+.5*(n1.g-.5)));
 vec3 bump=vec3(n2.r-.5,0.,n2.b-.5)*.55*exp(-d/170.)+vec3(n1.b-.5,0.,n1.r-.5)*.35*mid*(.4+rock*.8);
 if(d<140.){float h=dot(mix(lawn,pebble,rock),vec3(.33));vec3 vx=dFdx(v),vz=dFdy(v),r1=cross(vz,n),r2=cross(n,vx);float q=dot(vx,r1);vec3 g=(dFdx(h)*r1+dFdy(h)*r2)*sign(q)/max(abs(q),1e-6)*.02;bump-=g/(1.+1.6*length(g))*near;}
 if(B.y>.02){if(road){vec3 c=vec3(.25,.205,.145)*(1.+grit)*mix(vec3(1.),pebble,.8);c=mix(c,k,.55*smoothstep(.55,.2,roadE)*step(0.,.6-roadE));k=mix(c,k,smoothstep(roadW-.6,roadW+.9,roadE));}
  for(int i=0;i<8;i++){vec2 q=p-sa[i].xy;if(dot(q,q)>(sb[i].x+75.)*(sb[i].x+75.))continue;q=vec2(dot(q,sa[i].zw),dot(q,vec2(-sa[i].w,sa[i].z)));vec2 e=abs(q)-sb[i].xy;if(max(e.x-60.,e.y-14.)>0.)continue;float kind=sb[i].z,hard=step(kind,.5),edge=max(e.x,e.y)+(hard>.5?0.:(n1.r-.5)*3.5+(n2.r-.5)*1.6);vec3 c=sc[i].rgb;
   k=mix(k,mix(k,vec3(.125,.165,.045)*(1.+grain),.7),smoothstep(9.,5.,max(e.x-26.,e.y))*(1.-hard)*step(kind,1.5)); // mown edge
   if(kind<.5){c*=.85+.35*n1.g*.6+.25*n2.r;float cl=step(abs(q.y),.32)*step(fract(q.x/40.),.5)*step(e.x,-40.),bar=step(-28.,e.x)*step(e.x,-8.)*step(.42,fract(q.y/2.4))*step(e.y,-1.2),side=step(-.7,e.y)*step(e.y,-.3);c=mix(c,vec3(.72,.72,.69)*(.8+.3*n2.g),max(max(cl,bar),side)*.92);c=mix(c,vec3(.04),.5*exp(-pow((abs(q.y)-1.6)/1.1,2.))*exp(-pow((abs(q.x)-sb[i].x*.72)/90.,2.)));}
   else{if(kind<2.5)c=mix(c,k,.35);if(sb[i].w>2.5)c*=(1.+grit)*mix(vec3(1.),pics(sb[i].w,q,sb[i].w>5.5?9.:3.2,vec2(dot(px,sa[i].zw),dot(px,vec2(-sa[i].w,sa[i].z))),vec2(dot(pz,sa[i].zw),dot(pz,vec2(-sa[i].w,sa[i].z))),pick),exp(-d/300.));else c*=(1.+grain)*lawn;float rut=exp(-pow((abs(q.y+(n0.r-.5)*2.)-1.15)/.32,2.));c*=1.-.26*rut*(kind>1.5?1.:.5);if(kind>3.5){float puddle=smoothstep(.60,.68,n1.g+.10*rut);c*=1.-.35*puddle;gloss=max(gloss,puddle*.9);}if(kind>.9&&kind<1.5)c*=.94+.10*step(.5,fract(q.y/6.));}
   if(kind<.5&&max(e.x,e.y)<-1.2)ploughed=.70;float in_=1.-smoothstep(-1.2,hard>.5?-1.15:.8,edge);k=mix(k,c,in_);loose=mix(loose,kind<.5?0.:kind<1.5?.12:kind<2.5?.2:sb[i].w>5.5?.75:.45,in_);bump*=1.-in_*(hard>.5?.92:.35);rock*=1.-in_;}}
 if(amb.w>.01){float c=amb.w*(1.-ploughed)*smoothstep(.62,.40,steep2-.12*(R2.b-.5)),z=smoothstep(.02,.35,c*1.25-.42*(1.-n1.g)*(1.-c*.75)-.26*lawn.g*(1.-c*.8)-.25*smoothstep(.2,.6,wood)*(1.-c*.6));float old=snow;snow=max(snow,z);k=mix(k,vec3(.70,.74,.81)*(.94+.10*n1.r+(n2.g-.5)*.10*near)*(1.-.30*smoothstep(.3,.7,wood)),z);{float a=top.w,s=texture(noiseT,vec2(dot(p,vec2(cos(a),sin(a)))/19.,dot(p,vec2(-sin(a),cos(a)))/5.5)).r-.5,t=texture(noiseT,vec2(dot(p,vec2(cos(a),sin(a)))/3.4,dot(p,vec2(-sin(a),cos(a)))/1.1)).g-.5;bump=mix(bump,vec3(s*1.2*exp(-d/260.)+t*.5*near+(n1.r-.5)*.5*mid,0.,s*.8*exp(-d/260.)+(n1.b-.5)*.5*mid),z*.85);}gloss=max(gloss*(1.-z),z*.12);k=mix(k,vec3(.36,.39,.42),ploughed*.5*amb.w);}
 if(gnd.w>.01){vec2 a=vec2(cos(top.w),sin(top.w)),q=vec2(dot(p,a)-sunC.w*1.0,dot(p,vec2(-a.y,a.x)));q.y+=(n0.r-.5)*9.+(n1.r-.5)*.8;float r=texture(noiseT,q/vec2(70.,7.)).r*.6+texture(noiseT,(q-vec2(sunC.w*.25,0.))/vec2(26.,2.2)).g*.4;k=mix(k,vec3(.86,.89,.94),gnd.w*smoothstep(.42,.85,r)*(.50+.25*step(.5,ploughed))*exp(-d/900.));}
 float dent=0.;if(marks.z>0.&&d<150.){vec2 t=abs(p-marks.xy);if(max(t.x,t.y)<96.){vec2 q=p/204.8;float e=1./2048.,a=texture(trackT,q.yx).r-.502,f=exp(-d/60.),much=max(snow,loose)*f;vec2 g=vec2(texture(trackT,q.yx+vec2(0.,e)).r-a,texture(trackT,q.yx+vec2(e,0.)).r-a)-.502;dent=clamp(-a*2.4,0.,1.)*much;bump.xz=bump.xz*(1.-.7*dent)-g*7.*much;k*=1.-dent*mix(.50,.30,snow)+clamp(a*3.,0.,1.)*.10*much;}}
 k*=1.-.35*fog.z*(1.-snow);gloss=max(gloss,fog.z*.45*smoothstep(.5,.72,n1.b)*exp(-d/130.));n=normalize(n+bump);
 o=vec4(screen(fogged(lit(k,n,v,w,gloss,A.w*(1.-.45*dent)),v)),1.);}`;
/* solid things. a: place, n: direction, c: colour and shine (250 and more: a window that is lit at night) */
const M_V = HEAD + `
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec4 c;uniform mat4 M;uniform float size;out vec3 v,m,l;out vec4 k;
void main(){l=a*size;v=(M*vec4(l,1.)).xyz;m=mat3(M)*n;k=vec4(c.rgb*c.rgb,c.a);gl_Position=VP*vec4(v,1.);}`;
const M_F = HEAD + LIGHT + `
in vec3 v,m,l;in vec4 k;out vec4 o;uniform float alpha,own,weave;uniform vec3 glow;
void main(){vec3 n=normalize(m);if(dot(n,v)>0.)n=-n;vec3 c=k.rgb;float g=k.a;vec3 w=v+eye.xyz;
 if(own<.5){vec4 q=texture(noiseT,vec2(w.x+w.z,w.y*1.7)/3.1);c*=.80+.40*q.r;float z=amb.w*smoothstep(.35,.6,n.y);c=mix(c,vec3(.80,.84,.90),z);if(z>.4)g=min(g,.2);}else{float q=texture(noiseT,l.xy*.9+l.z*.7).r;c*=.93+.14*q;}
 vec3 s;lampK=own>.5?.12:1.;if(g>.97&&own<.5){float on=fog.w*step(.32,fract(dot(floor(w.xz/7.),vec2(.37,.61))));s=lit(c,n,v,w,.8,1.)+on*vec3(1.,.55,.20)*.16;}else{s=lit(c,n,v,w,g,own>1.5?.55:1.);}
 s+=c*glow;o=vec4(screen(fogged(s,v)),alpha);}`;
const DEPTH_F = `#version 300 es
precision highp float;void main(){}`;
/* trees. i: place and size, j: kind, turn, tint */
const LEAF = `
uniform sampler2D leafT;
const vec3 PINE=vec3(.038,.068,.033);
float cut(float a){return clamp((a-.42)/max(fwidth(a),.0001)+.5,0.,1.);}
`;
const TREE_V = HEAD + `
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec4 c;layout(location=3) in vec4 i;layout(location=4) in vec3 j;uniform vec4 rng;out vec3 v,m;out vec4 k;out float tint;
void main(){float s=i.w,t=j.y,q=cos(t),r=sin(t);vec3 p=vec3(q*a.x+r*a.z,a.y,-r*a.x+q*a.z)*s;m=vec3(q*n.x+r*n.z,n.y,-r*n.x+q*n.z);p.x+=a.y*a.y*s*rng.z*sin(eye.w*1.7+i.x*.13+i.z*.17);if(c.a>.5)p+=vec3(sin(eye.w*3.1+a.x*40.+i.x),sin(eye.w*2.3+a.z*37.),0.)*rng.z*s*.12;v=p+i.xyz-eye.xyz;if(length(i.xz-eye.xz)>rng.y)v=vec3(0.,1e6,0.);k=c;tint=j.z;gl_Position=(rng.w>.5?shB:VP)*vec4(v,1.);}`;
const TREE_F = HEAD + LIGHT + LEAF + `
in vec3 v,m;in vec4 k;in float tint;out vec4 o;
void main(){vec3 n=normalize(m),e=normalize(v),w=v+eye.xyz;if(k.a<.5){vec4 q=texture(noiseT,vec2(w.x+w.z,w.y*.25)*1.7);o=vec4(screen(fogged(lit(k.rgb*k.rgb*(.55+.9*q.r),n,v,w,0.,.7),v)),1.);return;}
 vec4 t=texture(leafT,k.rg);float a=cut(t.a);if(a<.03)discard;vec4 q=texture(noiseT,w.xz/9.+w.y/7.);vec3 c=mix(PINE*tint*(.45+1.15*t.r)*(.80+.40*q.r),vec3(.74,.79,.86),amb.w*.85*smoothstep(.55,1.05,k.b*.55+t.r*.55+(q.g-.5)*.5));n=normalize(n+(q.rgb-.5)*.6);
 float s=sunlit(v,w,n)*(.35+.65*k.b),l=max(0.,dot(n,sun.xyz)*.75+.25),through=pow(max(0.,dot(e,sun.xyz)),4.)*1.1+.18*max(0.,-dot(n,sun.xyz));
 vec3 z=c*(sunC.rgb*l*s+mix(gnd.rgb,amb.rgb,n.y*.5+.5)*(.25+.80*k.b)+lamps(v,n))+c*vec3(1.25,1.15,.5)*sunC.rgb*through*s;o=vec4(screen(fogged(z,v)),a);}`;
const TREED_F = `#version 300 es
precision highp float;in vec4 k;uniform sampler2D leafT;void main(){if(k.a>.5&&texture(leafT,k.rg).a<.4)discard;}`;
/* far trees: one flat picture each */
const CARD_V = HEAD + `
layout(location=3) in vec4 i;layout(location=4) in vec3 j;uniform vec4 rng;out vec2 uv;out vec3 v;out float tint;flat out vec3 side;
void main(){vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);vec3 c=i.xyz-eye.xyz;float d=length(c.xz),keep=fract(j.y*7.3+j.z*3.1);vec3 r=normalize(vec3(-c.z,0.,c.x));side=r;float s=i.w;v=c+r*(q.x-.5)*s*1.0+vec3(0.,q.y*s,0.);uv=q;tint=j.z;if(d<rng.x||d>rng.y*(.55+.45*keep))v=vec3(0.,1e6,0.);gl_Position=VP*vec4(v,1.);}`;
const CARD_F = HEAD + LIGHT + `
in vec2 uv;in vec3 v;in float tint;flat in vec3 side;out vec4 o;uniform sampler2D card;
void main(){vec4 t=texture(card,uv);float a=clamp((t.a-.33)/max(fwidth(t.a),.0001)+.5,0.,1.);if(a<.03)discard;vec2 q=uv*2.-1.;vec3 e=normalize(v),n=normalize(side*q.x*.9+vec3(0.,.45+.35*q.y,0.)-vec3(e.x,0.,e.z)*.6);vec3 c=t.rgb/max(t.a,.01);c=mix(c*c*tint,vec3(.74,.79,.86),amb.w*.8*smoothstep(.12,.42,c.g+.10*uv.y));vec3 w=v+eye.xyz;float s=sunlit(v,w,n),th=pow(max(0.,dot(e,sun.xyz)),4.)*.9;vec3 z=c*(sunC.rgb*(max(0.,dot(n,sun.xyz)*.75+.25)*(.45+.55*uv.y)+th*vec3(1.25,1.15,.5))*s+mix(gnd.rgb,amb.rgb,n.y*.5+.5)*(.40+.55*uv.y)+lamps(v,n));o=vec4(screen(fogged(z,v)),a);}`;
const BLADE_V = HEAD + GROUND + STRIPS + GRASS.replace('meadow(', 'meadow(') .replace('vec3 meadow', 'uniform sampler2D noiseT;vec3 meadow') + `
layout(location=0) in vec3 a;layout(location=3) in vec4 i;uniform vec4 rng;out vec3 v,k;out float up;
void main(){float R=rng.y;vec2 p=mod(i.xy-eye.xz,2.*R)-R+eye.xz;float d=length(p-eye.xz);vec4 A=textureLod(matA,muv(p),0.),B=textureLod(matB,muv(p),0.);float s=(.22+.5*i.w*i.w)*(1.-smoothstep(R*.6,R,d)),y=ground(p);if(A.z<.53||y>1950.||dot(A.xy-.5,A.xy-.5)>.09)s=0.;s*=(1.-.7*smoothstep(.2,.6,B.x))*(1.-smoothstep(.1,.6,amb.w));
 if(B.y>.01)for(int q=0;q<8;q++){vec2 e=p-sa[q].xy;e=abs(vec2(dot(e,sa[q].zw),dot(e,vec2(-sa[q].w,sa[q].z))))-sb[q].xy;float m=max(e.x,e.y);if(m<0.)s*=sb[q].z>.9&&sb[q].z<1.2?.22:sb[q].z>1.2&&sb[q].z<2.5?.5:0.;else if(m<9.)s*=.45;}
 float t=i.z*6.283,q=cos(t),r=sin(t);vec3 l=vec3(q*a.x+r*a.z,a.y,-r*a.x+q*a.z)*s;l.x+=a.y*a.y*s*rng.z*(sin(eye.w*2.6+p.x*.4+p.y*.3)+.6);v=vec3(p.x,y,p.y)+l-eye.xyz;if(s<.02)v=vec3(0.,1e6,0.);float dry;k=meadow(p,dry)*mix(.75,1.55,a.y)*(.8+.4*i.w);up=a.y;gl_Position=VP*vec4(v,1.);}`;
const BLADE_F = HEAD + LIGHT + `in vec3 v,k;in float up;out vec4 o;void main(){o=vec4(screen(fogged(lit(k,vec3(0.,1.,0.),v,v+eye.xyz,0.,.55+.45*up),v)),1.);}`;
const SKY_V = HEAD + `uniform vec3 R,U,F;out vec3 d;void main(){vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;d=F+q.x*R+q.y*U;gl_Position=vec4(q,1.,1.);}`;
const SKY_F = HEAD + LIGHT + `
in vec3 d;out vec4 o;uniform vec4 moon;uniform float over;uniform mediump sampler2DArray photoT;
vec2 dome(vec3 e,float a){float c=cos(a),s=sin(a);vec2 q=vec2(c*e.x-s*e.z,s*e.x+c*e.z);return .5+q/max(length(q),1e-4)*acos(clamp(e.y,0.,1.))/3.14159;}   // where a direction lies on the photo of the sky

float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){vec3 e=normalize(d);float y=e.y,s=max(0.,dot(e,sun.xyz));vec3 c=mix(top.rgb,haze(e),exp(-max(0.,y)*4.2));c=mix(c,haze(e),smoothstep(.02,-.02,y));
 if(fog.w>.05&&y>0.){vec3 q=e*190.,i=floor(q),f=fract(q)-.5;float r=h1(i);if(r>.982){vec3 a=vec3(h1(i+3.),h1(i+5.),h1(i+9.))-.5;float t=length(f-a*.5);c+=vec3(.9,.95,1.)*(.006+(r-.982)*9.*(r-.982)*60.)*9.*smoothstep(.30,.04,t)*fog.w*(1.-over)*smoothstep(0.,.25,y)*(.8+.2*sin(eye.w*3.+r*900.));}vec3 milky=texture(photoT,vec3(dome(e,.3),10.)).rgb;c+=milky*milky*vec3(.034,.037,.044)*fog.w*(1.-over)*smoothstep(.0,.3,y);}
 float m=dot(e,moon.xyz);c+=vec3(.85,.88,.95)*moon.w*(1.-over)*(smoothstep(.99994,.99997,m)*(.7+.5*nz(e.xy*60.).r)+.02*pow(max(0.,m),400.));
 c+=sunC.rgb*sun.w*(1.-over)*(smoothstep(.99995,.99999,s)*9.+pow(s,1400.)*1.3+pow(s,90.)*.07);
 if(y>.0&&cloud.z>.04){float n=texture(photoT,vec3(dome(e,.9+eye.w*.0004),9.)).r;c=mix(c,(amb.rgb*.85+sunC.rgb*(.13+.30*pow(s,8.)))*(.75+.4*n),smoothstep(.15,.95,n)*.60*smoothstep(.04,.30,y)*min(1.,cloud.z*3.)*(1.-over));}   // high clouds from a photo, lit by the sun of the moment
 c=mix(c,low.rgb*(1.05-.32*nz(e.xz/(max(y,.0)+.15)*.35+cloud.xy*2e-5).r),over*smoothstep(-.02,.06,y));o=vec4(screen(c),1.);}`;
/* clouds: a layer of air 1,200 m thick with a pattern in it. The program walks along every line of sight and adds up what it meets.
   It does this for few points, a little different in every picture, and joins the last pictures. */
const WIDE_V = HEAD + `uniform vec3 R,U,F;uniform float deep;out vec3 d;out vec2 uv;void main(){vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;d=F+q.x*R+q.y*U;uv=q*.5+.5;gl_Position=vec4(q,deep,1.);}`;
const FARNESS = `
uniform highp sampler2D depthT;uniform vec4 lens;   // near, far, part of the depth picture in use
float farness(vec2 u,vec3 d){float z=texture(depthT,u*lens.zw).r;if(z>=1.)return 30000.;if(z<=0.)return 1.;float a=2.*lens.x*lens.y/(lens.y+lens.x-(2.*z-1.)*(lens.y-lens.x))*length(d);return a<200.?30000.:min(a,30000.);}
`;
const CLOUD_F = HEAD + LIGHT + FARNESS + `
in vec3 d;in vec2 uv;layout(location=0) out vec4 o;layout(location=1) out vec4 o2;uniform highp sampler3D shape;uniform sampler2D cloudA,cloudB;uniform vec4 run,past;uniform mat4 was;uniform vec3 shift;
float dens(vec3 p,float lod,bool fine){float h=(p.y-cloud.w)/1200.;if(h<0.||h>1.)return 0.;vec2 f=textureLod(cloudShade,(p.xz-cloud.xy)/28800.,0.).rg;float c=clamp((f.r-1.+cloud.z*1.3)/.34,0.,1.);if(c<=0.)return 0.;
 float tall=mix(.20+(.25+.70*f.g)*c,.46,smoothstep(.72,.97,cloud.z)),k=c*smoothstep(0.,.07,h)*(1.-smoothstep(tall*.30,tall,h));if(k<.03)return 0.;
 vec3 q=vec3(p.x-cloud.x,p.y,p.z-cloud.y);float n=textureLod(shape,q/3700.,lod).r,e=clamp((n-1.+k)/k,0.,1.);if(e<=0.)return 0.;
 if(fine){float m=textureLod(shape,q/610.+vec3(0.,-eye.w*.0015,0.),lod).g;m=mix(m,1.-m,clamp(h*7.,0.,1.))*.56;e=clamp((e-m)/(1.-m),0.,1.);}return e;}
float hg(float g,float m){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
void main(){vec3 e=normalize(d);float scene=farness(uv,d),T=1.,tm=0.,wt=0.;
 if(run.w>0.){vec2 c=floor(gl_FragCoord.xy/8.);if(mod(c.x+c.y+run.z,2.)>.5){float a=texture(cloudB,uv*past.xy).r;vec4 w=was*vec4(e*a+shift,1.);vec2 u=w.xy/w.w*.5+.5;if(a>0.&&w.w>0.&&all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.)))&&abs(texture(cloudB,u*past.xy).g-scene)<=.2*scene){o=texture(cloudA,u*past.xy);o2=vec4(a,scene,0.,1.);return;}}}
 float b=cloud.w-eye.y,t0=0.,t1=min(scene,26000.);vec3 L=vec3(0.);
 if(abs(e.y)<1e-4)e.y=1e-4;float a0=b/e.y,a1=(b+1200.)/e.y;t0=max(0.,min(a0,a1));t1=min(t1,max(a0,a1));
 if(t1>t0&&cloud.z>.02){float N=run.x,s=max((t1-t0)/N,55.),j=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))+run.z*.618034),t=t0+s*j,mu=dot(e,sun.xyz),ph=min(2.4,.5*hg(.55,mu)+.5*hg(-.2,mu));
  for(float i=0.;i<N;i++){if(t>t1||T<.02)break;vec3 p=vec3(eye.x,eye.y,eye.z)+e*t;float lod=clamp(log2(s/70.)-.6,0.,3.),q=dens(p,lod*.5,true);
   if(q>0.){float x=q*.055*(1.-smoothstep(19000.,26000.,t)),h=clamp((p.y-cloud.w)/700.,0.,1.),tau=0.,l=45.;vec3 r=p;for(float k=0.;k<run.y;k++){r+=sun.xyz*l;tau+=dens(r,1.,false)*l*.060;l*=1.9;}
    vec3 S=sunC.rgb*1.15*ph*(.76*exp(-tau)+.24*exp(-tau*.16))*(.55+.45*min(1.,q*4.))+mix(amb.rgb*.42+gnd.rgb*.8,amb.rgb*1.15,sqrt(h));
    float f=exp(-x*s),g=T*(1.-f);L+=S*g;tm+=t*g;wt+=g;T*=f;}
   t+=s;}
 }
 vec4 c=vec4(0.);tm=wt>.001?tm/wt:min(8000.,max(t0,500.));if(wt>.001)c=vec4(screen(fogged(L/wt*(1.-.62*fog.w),e*tm))*wt,wt);
 vec4 w=was*vec4(e*tm+shift,1.);vec2 u=w.xy/w.w*.5+.5;float keep=run.w;if(w.w>0.&&all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.)))){vec4 h=texture(cloudA,u*past.xy);float z=texture(cloudB,u*past.xy).g;if(abs(z-scene)>.2*scene)keep=0.;c=mix(c,h,keep);}
 o=c;o2=vec4(tm,scene,0.,1.);}`;
/* lays the clouds over the picture at full size, without spilling over the edges of mountains */
const COVER_F = HEAD + LIGHT + FARNESS + `
in vec3 d;in vec2 uv;out vec4 o;uniform sampler2D cloudA,cloudB;uniform vec4 past;
void main(){float z=farness(uv,d);vec2 q=uv*past.zw-.5,f=fract(q);ivec2 b=ivec2(floor(q)),m=ivec2(past.zw)-1;vec4 s=vec4(0.);float n=0.;
 for(int i=0;i<4;i++){ivec2 k=ivec2(i&1,i>>1),p=clamp(b+k,ivec2(0),m);vec2 a=mix(1.-f,f,vec2(k));float w=a.x*a.y+.002;w*=1./(.02+abs(texelFetch(cloudB,p,0).g-z)/z);s+=texelFetch(cloudA,p,0)*w;n+=w;}o=s/n;}`;
/* the finish: glow around bright things, a little colour, darker corners */
const GLOW_F = `#version 300 es
precision highp float;in vec2 uv;in vec3 d;out vec4 o;uniform sampler2D sceneT;uniform vec4 part,go;   // part in use, limit | direction, brightness limit
void main(){vec2 u=uv*part.xy;if(go.w>0.){vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=texture(sceneT,min(u+(vec2(i&1,i>>1)*2.-1.)*go.xy,part.zw)).rgb;c*=.25;float l=max(c.r,max(c.g,c.b));o=vec4(c*smoothstep(go.w,1.02,l),1.);return;}
 vec3 c=texture(sceneT,u).rgb*.227;float w[4]=float[4](.194,.121,.054,.016);for(int i=0;i<4;i++){vec2 k=go.xy*float(i+1);c+=(texture(sceneT,min(u+k,part.zw)).rgb+texture(sceneT,max(u-k,vec2(0.))).rgb)*w[i];}o=vec4(c,1.);}`;
/* the last step, on the finished picture, as a camera and a film lab would do it: lens, movement, glow, flare, colours.
   film: contrast, colour, warmth, hue | tone: highlights, shadows, warm lights and cool shadows, darker corners | glass: bend, colour edges, soft edges, movement | extra: flare, grain, shape of the picture, nearest thing that may blur */
const LAST_F = `#version 300 es
precision highp float;in vec2 uv;in vec3 d;out vec4 o;uniform sampler2D sceneT,glowT;uniform highp sampler2D depthT;uniform vec4 part,glow,look,ray,film,tone,glass,extra,lens;uniform mat4 was;uniform vec3 shift;   // look: night, sharpness, strength of the glow, time | ray: where the sun is, strength
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
vec3 at(vec2 q){return texture(sceneT,clamp(q*part.xy,vec2(0.),part.zw)).rgb;}
vec3 lit(vec2 q){return texture(glowT,clamp(q*glow.xy,vec2(0.),glow.zw)).rgb;}
float away(vec2 q){float z=texture(depthT,clamp(q,0.,1.)*part.xy).r;return z<=0.?0.:2.*lens.x*lens.y/(lens.y+lens.x-(2.*z-1.)*(lens.y-lens.x));}
float disc(vec2 q,vec2 c,float r,float soft){vec2 e=(q-c)*vec2(extra.z,1.);return smoothstep(r,r*soft,length(e));}
void main(){vec2 p=uv-.5;float r2=dot(p,p),n=h(gl_FragCoord.xy);vec2 q=.5+p*(1.-glass.x*(.5-r2)),x=1./(vec2(textureSize(sceneT,0))*part.xy);
 vec3 c=at(q),raw=c,a=at(q+vec2(x.x,0.)),b=at(q-vec2(x.x,0.)),e=at(q+vec2(0.,x.y)),f=at(q-vec2(0.,x.y)),lo=min(c,min(min(a,b),min(e,f))),hi=max(c,max(max(a,b),max(e,f)));c=clamp(c+(c*4.-a-b-e-f)*look.y,lo,hi);
 float side=smoothstep(.10,.42,r2);
 if(glass.w>0.){float z=away(q);if(z>extra.w){vec4 w=was*vec4(d*z+shift,1.);vec2 v=(uv-(w.xy/w.w*.5+.5))*glass.w;float l=length(v*vec2(extra.z,1.));if(w.w>0.&&l>.0012){v*=min(1.,.035/l);vec3 s=c;float k=1.;for(int i=0;i<6;i++){vec2 t=q+v*((float(i)+n)/6.-.5);if(away(t)>extra.w){s+=at(t);k+=1.;}}c=s/k;}}}
 if(glass.z*side>.02){float w=glass.z*side*.0042;vec3 s=c;for(int i=0;i<6;i++){float g=float(i)*1.0472+n*6.283;s+=at(q+vec2(cos(g)/extra.z,sin(g))*w*(i%2==0?1.:.55));}c=mix(c,s/7.,min(1.,side*1.6));}
 if(glass.y>0.&&r2>.05){vec2 k=p*(r2-.05)*glass.y*.017;c.r+=at(q+k).r-raw.r;c.b+=at(q-k).b-raw.b;c=max(c,0.);}
 vec3 g=lit(q);if(ray.z>0.){vec2 s=(ray.xy-uv)/14.,t=uv+s*n;vec3 r=vec3(0.);for(int i=0;i<12;i++){r+=lit(t);t+=s;}g+=r/12.*ray.z;
  if(extra.x>0.&&min(ray.x,ray.y)>-.05&&max(ray.x,ray.y)<1.05){float on=0.;for(int i=0;i<5;i++){vec3 k=at(ray.xy+(i==4?vec2(0.):(vec2(i&1,i>>1)-.5)*.014));on+=smoothstep(.80,.97,min(k.r,k.g*1.02));}on*=.2*extra.x*min(1.,ray.z*2.4);if(on>.01){vec2 m=vec2(1.)-2.*ray.xy;vec3 l=vec3(0.);
   l+=vec3(.20,.34,.16)*disc(uv,ray.xy+m*.42,.030,.55)+vec3(.34,.18,.10)*disc(uv,ray.xy+m*.66,.017,.4)+vec3(.12,.24,.36)*disc(uv,ray.xy+m*1.12,.075,.80)*.7+vec3(.30,.22,.10)*disc(uv,ray.xy+m*.86,.045,.7)*.5+vec3(.18,.13,.34)*disc(uv,ray.xy+m*1.34,.12,.85)*.45;
   float w=length((uv-ray.xy)*vec2(extra.z,1.));l+=mix(vec3(.5,.1,.05),vec3(.08,.25,.5),smoothstep(.215,.245,w))*smoothstep(.20,.23,w)*smoothstep(.26,.235,w)*.28;l+=vec3(.45,.55,.75)*exp(-abs(uv.y-ray.y)*240.)*exp(-abs(uv.x-ray.x)*4.5)*.40;g+=l*on*2.1;}}}
 c=1.-(1.-min(c,1.))*(1.-min(vec3(1.),g*look.z));
 // colours: contrast, highlights and shadows, warm lights and cool shadows, colour strength, warmth, hue
 c=mix(c,c*c*(3.-2.*c),film.x);float l=dot(c,vec3(.30,.58,.12)),up=smoothstep(.45,.95,l),dn=1.-smoothstep(.0,.42,l);c+=tone.x*up*(tone.x>0.?(1.-c)*.45:c*.22)+tone.y*dn*(tone.y>0.?.10*(1.-c):c*.45);
 c*=mix(vec3(1.),mix(vec3(.90,1.01,1.09),vec3(1.05,1.005,.92),smoothstep(.12,.75,l)),tone.z);c*=vec3(1.+.09*film.z,1.+.012*film.z,1.-.12*film.z);
 l=dot(c,vec3(.30,.58,.12));float full=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));c=mix(vec3(l),c,max(0.,1.05-.13*look.x+film.y*(film.y>0.?1.-.6*full:1.)));
 if(abs(film.w)>.001){vec3 k=vec3(.57735);float s=sin(film.w),t=cos(film.w);c=c*t+cross(k,c)*s+k*dot(k,c)*(1.-t);}
 float w=length(p*vec2(mix(1.,extra.z,.35),1.));c*=1.-tone.w*smoothstep(.28,.92,w);c+=(h(gl_FragCoord.xy+look.w)-.5)*(1./200.+extra.y*.10*(1.-.6*l));o=vec4(c,1.);}`;
/* small bright points, dust and rain */
const DOT_V = HEAD + `layout(location=0) in vec4 a;layout(location=1) in vec4 c;uniform float px;out vec4 k;void main(){vec3 v=a.xyz-eye.xyz;k=c;float d=length(v);gl_Position=VP*vec4(v,1.);gl_PointSize=clamp(a.w*px/max(d,1.),3.2,150.);k.a*=exp(-fog.x*d*.6)*(1.-smoothstep(.6,.95,cloud.z)*smoothstep(cloud.w+100.,cloud.w+500.,max(eye.y,a.y))*step(min(eye.y,a.y),cloud.w));gl_Position.z-=.0004*gl_Position.w;}`;
const DOT_F = `#version 300 es
precision highp float;in vec4 k;out vec4 o;void main(){float r=length(gl_PointCoord-.5)*2.;float a=exp(-r*r*18.)+.22*exp(-r*r*4.)-.004;if(a<=0.)discard;o=vec4(k.rgb+vec3(.6)*exp(-r*r*30.),a*k.a);}`;
const RAW_V = HEAD + `layout(location=0) in vec3 a;layout(location=1) in vec4 c;layout(location=2) in vec2 t;out vec4 k;out vec3 v;out vec2 uv;void main(){v=a;k=c;uv=t;gl_Position=VP*vec4(a,1.);}`;
const RAW_F = HEAD + LIGHT + `in vec4 k;in vec3 v;in vec2 uv;out vec4 o;void main(){float r=dot(uv,uv);if(r>1.)discard;vec3 c=k.rgb*(amb.rgb+sunC.rgb*.5+lamps(v,vec3(0.,1.,0.)));o=vec4(screen(fogged(c,v)),k.a*(1.-r));}`;
/* rain and snow: every flake is worked out from its number, so nothing has to be sent for it */
const FLAKE_V = HEAD + `uniform vec3 R,U,off,rel;uniform vec4 box;uniform float px;out vec2 uv;out vec3 v;out float k;
vec3 h3(float n){vec3 p=fract(vec3(n)*vec3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return fract((p.xxy+p.yzz)*p.zyx);}
void main(){vec3 r=h3(float(gl_InstanceID)+1.),p=mod(r*box.x+off+box.z*.35*vec3(sin(eye.w*1.3+r.x*40.),.3*sin(eye.w*2.+r.y*50.),cos(eye.w*1.1+r.z*45.)),box.x)-box.x*.5;float d=length(p),s=box.y*(.6+.8*r.y),w=max(s,.75*d/px);vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;
 vec3 e=p/max(d,.01),t=rel*box.w,a=t-e*dot(t,e);float l=length(a);vec3 y=l>1e-4?a/l:U,x=normalize(cross(y,e));uv=q;v=p+x*q.x*w+y*q.y*(w+l*.5);k=min(1.,s/w)*(1.-smoothstep(box.x*.36,box.x*.5,d))*smoothstep(.5,1.2,d)*w/(w+l*.35);gl_Position=VP*vec4(v,1.);}`;
const FLAKE_F = HEAD + LIGHT + `in vec2 uv;in vec3 v;in float k;out vec4 o;uniform vec4 box;void main(){float r=dot(uv,uv);if(r>1.)discard;vec3 c=mix(vec3(.55,.60,.66),vec3(.95,.97,1.),box.z)*(amb.rgb*1.25+sunC.rgb*.45+lamps(v,-normalize(v))*3.);o=vec4(screen(c),k*(1.-r)*mix(.55,1.,box.z));}`;
/* instrument faces and screens: a picture that also shines by itself */
const FACE_V = HEAD + `layout(location=0) in vec3 a;layout(location=1) in vec2 t;layout(location=2) in vec3 n;uniform mat4 M;out vec2 uv;out vec3 v,m;void main(){v=(M*vec4(a,1.)).xyz;uv=t;m=mat3(M)*n;gl_Position=VP*vec4(v,1.);}`;
const FACE_F = HEAD + LIGHT + `in vec2 uv;in vec3 v,m;out vec4 o;uniform sampler2D card;uniform vec3 glow;uniform vec4 flat_;
void main(){vec4 t=flat_.a>0.?vec4(flat_.rgb,1.):texture(card,uv);if(t.a<.05)discard;vec3 c=pow(t.rgb/max(t.a,.01),vec3(2.2));vec3 s=lit(c,normalize(m),v,v+eye.xyz,0.,.7)+c*glow;o=vec4(screen(s),t.a);}`;
const BAKE_V = `#version 300 es
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec4 c;out vec4 k;out vec3 m;void main(){k=c;m=n;gl_Position=vec4(a.x*1.98,a.y*1.98-.99,-a.z*.4,1.);}`;
const BAKE_F = `#version 300 es
precision highp float;in vec4 k;in vec3 m;out vec4 o;` + LEAF + `void main(){if(k.a<.5){o=vec4(k.rgb*.8,1.);return;}vec4 t=texture(leafT,k.rg);if(t.a<.42)discard;o=vec4(sqrt(PINE*(.45+1.15*t.r)*(.30+.75*k.b)*(.85+.25*m.y)),1.);}`;
root.X1Shaders = {TREED_F, FLAKE_V, FLAKE_F, T_V, T_F, M_V, M_F, DEPTH_F, TREE_V, TREE_F, CARD_V, CARD_F, BLADE_V, BLADE_F, SKY_V, SKY_F, WIDE_V, CLOUD_F, COVER_F, GLOW_F, LAST_F, DOT_V, DOT_F, RAW_V, RAW_F, FACE_V, FACE_F, BAKE_V, BAKE_F};
})(window);
