/* Programs that run on the graphics chip. All light is added up in linear values and turned into screen colours at the end. */
(function (root) {
'use strict';
const HEAD = `#version 300 es
precision highp float;precision highp int;precision highp sampler2DShadow;
layout(std140) uniform Frame{mat4 VP;vec4 eye,sun,sunC,top,low,amb,gnd,fog,cloud,cam;mat4 shA,shB;vec4 lp[4],ld[4],lc[4];mat4 shC;vec4 more,bolt;};
// eye.w time | sun.w 1 by day, 0 by night | fog: thickness, height, wet, night | cloud: drift x, drift z, cover, base | cam: exposure, wide shadows on, cabin light, lamps on
// more: number of the picture, far shadows on, storm clouds, how flat the clouds are | low.w how high the cloud layer reaches | lp[0].w height of the heaps, lp[1].w thickness of the flat clouds | cam.z depth of the small shadow box
// bolt: where lightning glows, seen from the camera, and how bright its light is now
// amb.w snow on the ground | gnd.w snow blowing along the ground, sunC.w how far it has blown, top.w direction of the wind
`;
// screen: very bright light is pressed together before it becomes a colour, so the sky around the sun keeps its shades
const LIGHT = `
uniform sampler2DShadow shadeA,shadeB,shadeC;uniform sampler2D hillShade,cloudShade,noiseT;
vec3 screen(vec3 c){c*=cam.x;float L=max(c.r,max(c.g,c.b));if(L>.55)c*=(.55+(L-.55)/(1.+(L-.55)/1.9))/L;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}
vec3 haze(vec3 d){float s=max(0.,dot(d,sun.xyz));return low.rgb*(1.-.22*pow(s,5.)*sun.w)+sunC.rgb*(pow(s,6.)*.035+pow(s,60.)*.10)*sun.w;}
vec3 fogged(vec3 c,vec3 v){float d=length(v),h=v.y+eye.y,sea=smoothstep(.72,.97,cloud.z)*smoothstep(cloud.w+230.,cloud.w+420.,eye.y)*smoothstep(15000.,24000.,d);
 if(sea>0.&&h<cloud.w+260.){vec2 p=eye.xz+v.xz*min(1.,(eye.y-cloud.w-200.)/max(1.,-v.y))-cloud.xy;float a=texture(noiseT,p/5200.).r*.5+texture(noiseT,p/1900.+.3).g*.32+texture(noiseT,p/620.).b*.18;c=mix(c,amb.rgb*(.75+.5*a)+sunC.rgb*(.10+.42*a),sea*smoothstep(cloud.w+260.,cloud.w+120.,h));}   // a closed layer of cloud seen from above
 float k=fog.x*d*.5*(exp(-max(eye.y,0.)/fog.y)+exp(-max(h,0.)/fog.y));return mix(haze(v/max(d,.01)),c,exp(-k*vec3(.72,1.,1.42)));}
float grainy(){return fract(52.9829189*fract(dot(gl_FragCoord.xy+5.588238*more.x,vec2(.06711056,.00583715))));}          // a number that differs from point to point and from picture to picture; joining the pictures smooths it away
const vec2 RING[5]=vec2[5](vec2(.316,0.),vec2(-.404,.370),vec2(.062,-.704),vec2(.509,.664),vec2(-.934,-.166));
float soft(sampler2DShadow t,vec3 q,float r,int N){float a=6.2832*grainy(),c=cos(a)*r,s=sin(a)*r,m=0.;for(int i=0;i<N;i++){vec2 k=RING[i];m+=texture(t,vec3(q.xy+vec2(c*k.x-s*k.y,s*k.x+c*k.y),q.z));}return m/float(N);}
#ifndef TAPS
#define TAPS 5
#endif
float rim(vec3 q){return q.z>1.?0.:smoothstep(1.,.88,2.*max(abs(q.x-.5),abs(q.y-.5)));}
// the plan of the clouds. In fair weather the big fields break up into many small heaps of their own (lp[2].w)
vec4 plan(vec2 u){vec4 f=textureLod(cloudShade,u,0.);if(lp[2].w>.01){vec2 g=textureLod(cloudShade,u*3.+vec2(.31,.17),0.).rg;f.r=mix(f.r,.30*f.r+.70*g.x,lp[2].w);f.g=mix(f.g,g.y,lp[2].w);}return f;}
float gaps(vec3 w){vec4 f=plan((w.xz-cloud.xy+sun.xz/max(.15,sun.y)*max(0.,cloud.w-w.y))/28800.);return max(smoothstep(.12,.75,(f.r-1.+cloud.z*1.3)/.34)*(1.-.2*more.w),more.z*smoothstep(.24,.44,f.b)*1.15);}          // how much cloud lies between here and the sun
float far2=1e12;
float sunlit(vec3 v,vec3 w,vec3 n){
 float hs=texture(hillShade,(w.xz-vec2(3520.,4512.))/32832.+.5).r;float s=smoothstep(-6.,10.,w.y-hs);if(s<=0.)return 0.;
 if(cloud.z>.02)s*=1.-.80*gaps(w)*step(w.y,cloud.w+200.);
 if(dot(v,v)>far2)return s;          // no shadow of an aircraft, tree or house is drawn that far
 // the shadow of the aircraft is sharp near it and gets softer the further it falls, as the sun is not a point
 vec3 q=(shA*vec4(v+n*.02,1.)).xyz*.5+.5;float in_=rim(q);if(in_>0.){float wide=max(0.,(q.z-.5)*2.*cam.z-1.2)*.0006;q.z-=.0010+wide*.02;s*=mix(1.,soft(shadeA,q,min(.03,.0010+wide),TAPS),in_);}
 // shadows of trees and houses: a fine picture around the camera, a coarse one for the forest further away
 float near=0.;if(cam.y>.5){q=(shB*vec4(v+n*.25,1.)).xyz*.5+.5;near=rim(q);if(near>0.){q.z-=.0007;s*=mix(1.,soft(shadeB,q,.0011,TAPS),near);}}
 if(more.y>.5&&near<1.){q=(shC*vec4(v+n*1.2,1.)).xyz*.5+.5;float k=rim(q)*(1.-near);if(k>0.){q.z-=.0012;s*=mix(1.,soft(shadeC,q,.0012,min(TAPS,3)),k*.9);}}
 return s;}
float lampK=1.;
vec3 lamps(vec3 v,vec3 n){vec3 c=vec3(0.);if(cam.w<.5)return c;for(int i=0;i<4;i++){if(lc[i].w<.5)continue;vec3 d=v-lp[i].xyz;float r=length(d);d/=r;float a=dot(d,ld[i].xyz);if(a<ld[i].w)continue;float k=smoothstep(ld[i].w,mix(ld[i].w,1.,.85),a);c+=lc[i].rgb*k*(.25+.75*max(0.,dot(n,-d)))/(r*r*.35+240.);}return c*lampK;}
vec3 flash(vec3 v,vec3 n){if(bolt.w<=0.)return vec3(0.);vec3 d=bolt.xyz-v;float r=length(d);return vec3(.74,.82,1.)*bolt.w*max(0.,dot(n,d/r))/(1.+r*r/1.2e7);}
vec3 lit(vec3 k,vec3 n,vec3 v,vec3 w,float gloss,float ao){
 vec3 e=v/max(length(v),.01);float l=max(0.,dot(n,sun.xyz)),s=l>0.?sunlit(v,w,n):0.;
 vec3 c=k*(sunC.rgb*l*s+mix(gnd.rgb,amb.rgb,n.y*.5+.5)*ao+lamps(v,n)+flash(v,n)*ao);
 if(gloss>0.){vec3 r=reflect(e,n);float f=.04+.60*pow(1.-max(0.,-dot(e,n)),5.);c=mix(c,mix(gnd.rgb*.5,mix(low.rgb,top.rgb,max(0.,r.y)),smoothstep(-.12,.10,r.y)),f*gloss*ao);c+=sunC.rgb*s*gloss*(.35*pow(max(0.,dot(r,sun.xyz)),70.));}
 return c;}
vec4 nz(vec2 p){return texture(noiseT,p);}
`;
const GROUND = `
uniform highp sampler2D high;uniform sampler2D matA,matB,rockT,mapT;   // mapT: the photo from space (square roots of the light), and in the last number how high the ground lies above the water
const vec2 MID=vec2(3520.,4512.);
float node(ivec2 i){i=abs(i)%2048;return texelFetch(high,(1024-abs(1024-i)).yx,0).r;}      // beyond the border: the mirror image
float ground(vec2 p){vec2 q=(p-MID)/32.+512.,f=fract(q);ivec2 i=ivec2(floor(q));float b=node(i+ivec2(1,0)),c=node(i+ivec2(0,1));return f.x+f.y<1.?(node(i)*(1.-f.x-f.y)+b*f.x+c*f.y):node(i+ivec2(1,1))*(f.x+f.y-1.)+c*(1.-f.x)+b*(1.-f.y);}
float level(float q){float b=q*255.,s=max(0.,96.-b);return (b-128.)/16.-.00355*s*s;}          // how high the ground lies above the water, or below it. See coded() in make_bc.py
vec2 muv(vec2 p){return ((p-MID)/32.+512.5).yx/1025.;}
// rock that stands out of steep ground; the same sum as in terrain.js, so that the wheels touch what you see
float crag(vec2 p,float c){vec2 n=(textureLod(matA,muv(p),0.).xy*255.-128.)/127.;float m=smoothstep(.10,.30,1.-sqrt(max(.05,1.-dot(n,n))));if(m<=0.)return 0.;m*=smoothstep(.55,.90,textureLod(mapT,(p-MID).yx/32768.+.5,2.).a);float l=log2(c);return m*(44.*(textureLod(rockT,p.yx/620.,max(3.,l-.28)).b-.5)+11.*(textureLod(rockT,p.yx/170.,max(5.,l+1.59)).b-.5));}
`;
const STRIPS = `
layout(std140) uniform Places{vec4 sa[8],sb[8],sc[8],ra[28],rb[28];};   // strips: place, direction | half length, half width, kind, - | colour. roads: ends | half width
`;
const GRASS = `
vec3 meadow(vec2 p,out float dry){vec4 a=texture(noiseT,p/2300.),b=texture(noiseT,p/310.+.37);dry=clamp(a.r*.75+b.g*.55-.18,0.,1.);return mix(vec3(.080,.122,.036),vec3(.165,.160,.066),dry)*(.86+.28*b.r);}
float tall(vec2 p){vec4 a=texture(noiseT,p/41.),b=texture(noiseT,p/9.7+.3);return clamp((a.r-.5)*1.7+(b.g-.5)*1.3+.46,0.,1.);}          // where the grass stands high: patches of some metres
vec2 bloom(vec2 p){vec4 a=texture(noiseT,p/137.+.7),b=texture(noiseT,p/14.);return vec2(smoothstep(.44,.66,a.g*.62+b.r*.38),clamp(.5+(texture(noiseT,p/310.+.2).b-.5)*2.6,0.,.999));}          // how many flowers, and which
`;
const T_V = HEAD + GROUND + `
layout(location=0) in vec2 g;uniform vec4 lv;out vec3 v,w;
void main(){vec2 p=lv.xy+g*lv.z,o=abs(p-eye.xz)/(lv.z*lv.w*.5);float m=clamp((max(o.x,o.y)-.70)/.2,0.,1.);p-=mod(g,2.)*lv.z*m;w=vec3(p.x,ground(p)+crag(p,lv.z*(1.+m)),p.y);v=w-eye.xyz;gl_Position=VP*vec4(v,1.);}`;
const T_F = HEAD + LIGHT + GROUND + STRIPS + GRASS + `
in vec3 v,w;out vec4 o;uniform float far3;
uniform mediump sampler2DArray photoT;uniform sampler2D trackT,flowT,waveT;uniform vec4 marks,pool,sea,swell[4];   // pool: middle of the moving water picture, its size, 1 when on. sea: height of the waves of the wind, time | swell: direction, 2 pi / length, half height
   // what the wheels pressed into the ground: middle, on
// a real photo of the ground. Two copies, shifted by an amount that changes from place to place, so that the repeat is not seen. 1 means no change
// fine: the sharper but slower way to read a picture at a slant, for high detail only
uniform float fine;
float size_(vec2 gx,vec2 gy){float a=max(dot(gx,gx),1e-12),b=max(dot(gy,gy),1e-12);return .5*(.68*log2(max(a,b))+.32*log2(min(a,b)))-.35;}          // a little sharper than the long side of the slanted pixel asks for
vec4 tap(sampler2D t,vec2 q,vec2 gx,vec2 gy,float bits){return fine>.5?textureGrad(t,q,gx,gy):textureLod(t,q,size_(gx,gy)+bits);}
vec3 shot(vec3 q,vec2 gx,vec2 gy,float lod){return fine>.5?textureGrad(photoT,q,gx,gy).rgb:textureLod(photoT,q,lod).rgb;}
vec3 pic(float l,vec2 q,vec2 gx,vec2 gy,float pick){float i=floor(pick*7.),f=smoothstep(.40,.60,pick*7.-i),lod=size_(gx,gy)+10.;vec2 a=sin(vec2(3.1,7.3)*i+l)*.5;vec3 c=f<.99?shot(vec3(q+a,l),gx,gy,lod):vec3(0.);if(f>.01)c=mix(c,shot(vec3(q+sin(vec2(3.1,7.3)*(i+1.)+l)*.5,l),gx,gy,lod),f);c*=2.;return c*c;}
vec3 pics(float l,vec2 p,float size,vec2 px,vec2 pz,float pick){return pic(l,p/size,px/size,pz/size,pick);}
float banks(vec2 p){return .22+3.4*pow(clamp(texture(noiseT,p/140.+.31).r*.7+texture(noiseT,p/47.).r*.45-.16,0.,1.),2.);}          // how high above the water the bare bank reaches
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
void main(){
 float d=length(v);vec2 p=w.xz;vec4 A=texture(matA,muv(p)),B=texture(matB,muv(p));vec3 n;n.xz=(A.xy*255.-128.)/127.*(1.-2.*mod(floor(muv(p).yx),2.));n.y=sqrt(max(.05,1.-dot(n.xz,n.xz)));float steep=1.-n.y;
 vec2 px=dFdx(p),pz=dFdy(p);vec4 Q=tap(mapT,(p-MID).yx/32768.+.5,px.yx/32768.,pz.yx/32768.,11.585);vec3 space=Q.rgb*Q.rgb*.356;{float l=dot(space,vec3(.333)),t=smoothstep(.03,.17,l);space*=mix(vec3(.58,.58,.47),vec3(1.06,1.04,.95),t);}          // measured: compared from above with the satellite picture, point by point
vec4 n1=texture(noiseT,p/47.),n2=vec4(.5),n3=vec4(.5),n0=texture(noiseT,p/190.);
 float pick=n0.b;vec3 lawn=vec3(1.),pebble=vec3(1.),far_=vec3(1.);   // fine detail is looked up only where it can be seen
 float roadE=1e3,roadW=0.;if(B.y>.02)for(int i=0;i<28;i++){float hw=rb[i].x;if(hw<=0.)break;vec2 a=p-ra[i].xy,b=ra[i].zw-ra[i].xy;a-=b*clamp(dot(a,b)/dot(b,b),0.,1.);float e=dot(a,a);if(e<roadE*roadE){roadE=sqrt(e);roadW=hw;}}roadE+=(n1.r-.5)*1.4;bool road=roadE<roadW+1.5;
 if(d<700.){n2=tap(noiseT,p/6.3,px/6.3,pz/6.3,8.);if(d<160.)n3=tap(noiseT,p/1.15,px/1.15,pz/1.15,8.);if(d<320.&&steep<.36)lawn=mix(vec3(1.),pics(2.,p,3.1,px,pz,pick),exp(-d/130.));if(d<360.&&(steep>.12||road||w.y>1700.||A.z<.62))pebble=mix(vec3(1.),pics(4.,p,3.4,px,pz,pick),exp(-d/150.));}
 if(d>60.&&steep<.36)far_=mix(vec3(1.),pics(8.,p,96.,px,pz,n0.g),smoothstep(60.,300.,d)*.75);
 float near=exp(-d/60.),mid=exp(-d/500.),deep=level(Q.a)+(n1.r-.5)*.22+(n2.g-.5)*.10*mid;
 if(deep<0.&&max(n.y,abs(normalize(cross(dFdx(v),dFdy(v))).y))>.80){                                    // water: you look through the surface to the stones on the bottom. Light fades on its way down and back, red first
  float dep=-deep*(.75+.5*n1.g),fall,run;vec4 big=texture(noiseT,p/430.+.17),part=texture(noiseT,p/97.+.61);vec4 way_=texture(flowT,(p-MID).yx/32768.+.5);vec2 fl=(way_.rg*255.-128.)/127.;fall=way_.b*way_.b;run=length(fl);fl/=max(run,.01);run=smoothstep(.05,.28,run);fl*=run*min(4.5,.7+12.*way_.b);{float hole=big.r*.75+part.g*.45+.12*n0.b;dep*=mix(1.,.30+1.55*hole*hole,(1.-run)*smoothstep(.9,2.6,dep)*smoothstep(14.,5.,dep));}vec3 e=v/d;vec2 g=vec2(cos(top.w),sin(top.w));          // the way the water runs was worked out for the whole map: from the mountains into the lakes and on
  float t=eye.w*.30,a=fract(t),b=fract(t+.5),m=abs(2.*a-1.);vec2 q0=p-fl*(a-.5)*3.3,q1=p-fl*(b-.5)*3.3+vec2(3.7,1.9),dr=g*eye.w*.55;          // the ripples travel with the stream, on lakes with the wind
  vec2 r=mix(texture(noiseT,(q0-dr*(1.-run))/9.).rg,texture(noiseT,(q1-dr*(1.-run))/9.).rg,m)+texture(noiseT,(p.yx-dr*1.6)/23.).gb-1.;if(d<260.)r+=(mix(textureLod(noiseT,q0/2.3,size_(px,pz)+6.8).ba,textureLod(noiseT,q1/2.3,size_(px,pz)+6.8).ba,m)-.5)*exp(-d/90.)*(.6+run);
  r*=(.055+.05*run+.30*min(.25,fall)+.10*fog.z)*mix(.35,1.,exp(-d/900.));float still_=smoothstep(.3,2.5,dep)*(1.-run),foam=0.,crest=0.;
  if(sea.x>.004&&d<1600.)for(int i=0;i<4;i++){vec4 k=swell[i];float a=k.z*dot(p,k.xy)-sqrt(9.81*k.z)*sea.y+2.2*(n1.a-.5),e_=k.w*still_*exp(-d*k.z*.0045);r-=k.xy*k.z*e_*cos(a);crest+=e_*sin(a);}
  if(sea.x>.16&&d<900.)foam+=smoothstep(.30,.62,crest/sea.x+.5*(n2.g-.5)+.55*(n1.b-.5))*smoothstep(.16,.42,sea.x)*.8*exp(-d/500.);          // white caps in strong wind
  if(pool.w>.5){vec2 u=(p-pool.xy)/pool.z+.5,e_=abs(u-.5);float in_=smoothstep(.5,.42,max(e_.x,e_.y));if(in_>0.){float c=1./512.;vec4 q=texture(waveT,u);vec2 s=vec2(texture(waveT,u+vec2(c,0.)).r-texture(waveT,u-vec2(c,0.)).r,texture(waveT,u+vec2(0.,c)).r-texture(waveT,u-vec2(0.,c)).r)/(2.*c*pool.z);float st=length(s);r-=s*1.25/(1.+1.7*st)*in_*mix(.55,1.,exp(-d/120.));foam+=in_*.5*smoothstep(.35,1.1,st)*smoothstep(.35,.8,n2.b*.6+n3.a*.4);float b=clamp(q.b,0.,1.),z=exp(-d/110.),web=1.-abs(2.*(n2.r*.5+n3.g*.3+n1.b*.2)-1.),lace=mix(.62,.62*web+.38*(n2.b*.6+n3.a*.4),z);foam+=in_*b*mix(.62,smoothstep(1.02-b*.80,1.18-b*.45,lace+.12),z);}}
  n=normalize(vec3(r.x,1.,r.y));
  vec3 q=reflect(e,n);q.y=abs(q.y);float f=.02+.98*pow(1.-max(0.,dot(-e,n)),5.),s=sunlit(v,w,vec3(0.,1.,0.)),ice=.62;
  vec3 u=refract(e,n,.752);float way=dep/max(.35,-u.y);vec2 bp=p+u.xz*min(way,6.);          // where the look meets the bottom
  // the bottom changes from place to place: pale silt, gravel, dark mud, slabs of grey rock, meadows of water plants. So the same clear water shows many shades
  vec4 u1=texture(noiseT,bp/173.+.23),u2=texture(noiseT,bp/41.+.52),u3=texture(noiseT,bp/13.);float calm=1.-run;vec3 bed=vec3(.205,.180,.132),stone_=mix(vec3(1.),pics(11.,bp,2.4,px,pz,pick)*1.05,exp(-d/320.));
  float silt=smoothstep(.50,.66,u1.r*.7+u2.g*.3)*calm,mud=smoothstep(.54,.70,u1.g*.68+u2.r*.32)*calm,slab=smoothstep(.60,.70,u1.b*.62+u2.b*.38),weed=smoothstep(.50,.66,u2.a*.55+u3.r*.25+u1.a*.25)*smoothstep(.35,1.1,dep)*smoothstep(6.5,3.,dep)*calm;
  bed=mix(bed,vec3(.355,.330,.245),silt);bed=mix(bed,vec3(.078,.068,.046),mud*(1.-.6*silt));bed=mix(bed,vec3(.150,.158,.162)*(.65+.7*u3.b),slab*.85);bed*=mix(stone_,vec3(1.),.75*max(silt,mud))*(.50+.95*u3.g);bed=mix(bed,vec3(.10,.115,.055),.45*smoothstep(.5,.72,texture(noiseT,bp/31.).r)*(1.-silt));bed=mix(bed,vec3(.030,.056,.016)*(.6+.9*texture(noiseT,bp/3.1).g),.85*weed);
  {float rk=texture(noiseT,bp/7.3+.4).g*.6+u2.r*.4,e_=smoothstep(.66,.70,rk);bed=mix(bed,vec3(.085,.083,.076)*(.6+.9*texture(noiseT,bp/1.7).r),e_*exp(-d/500.));bed*=1.-.45*smoothstep(.60,.66,rk)*(1.-e_)*exp(-d/500.);}          // large stones on the bottom, with a dark rim
  if(d<120.&&s>0.){vec2 cq=bp*.42;float ca=abs(texture(noiseT,cq/2.1+eye.w*.021).r-texture(noiseT,cq/2.4-eye.w*.017+.4).g);bed*=1.+s*exp(-dep*.55)*exp(-d/50.)*(1.6*pow(1.-min(1.,ca*5.),3.)-.25);}          // moving nets of light
  float path=way+dep;vec3 left=exp(-path*vec3(.501,.105,.096)),seen=space*vec3(.50,.80,.82),tint=mix(vec3(.004,.030,.050),vec3(.010,.058,.044),big.g),body=mix(tint*(1.-exp(-path*.30)),mix(seen,seen*vec3(.42,.72,1.02),smoothstep(2.6,8.5,dep)*.85*calm)*mix(vec3(1.),vec3(.30,.50,.70),smoothstep(7.,30.,dep)*calm)*(1.-exp(-path*.55)),smoothstep(1.2,3.8,dep));bed*=vec3(.60,.63,.62);          // deep water has the colour that the satellite sees
  vec3 c=(bed*left+body)*(amb.rgb+sunC.rgb*sun.y*s+lamps(v,n)*.5);c=mix(c,mix(low.rgb,top.rgb,pow(q.y,.6)),f);{float g=pow(max(0.,dot(q,sun.xyz)),170.),k=nz(w.xz*.083+eye.w*.021).r*.55+nz(w.zx*.27-eye.w*.037).g*.45;c+=sunC.rgb*s*g*(.10+1.7*smoothstep(.66-.20*g,.86-.20*g,k));}          // the sun on the water: many small glints instead of one white spot
 
  float white_=smoothstep(.025,.22,fall)*smoothstep(.50,.74,mix(texture(noiseT,q0/5.1).r,texture(noiseT,q1/5.1).r,m)*.62+n1.g*.30+.24*smoothstep(.08,.3,fall))*(.60-.25*smoothstep(.2,.5,fall))+.35*smoothstep(.10,.0,dep)*smoothstep(.45,.7,n2.r+.3*sin(eye.w*.7+n1.r*9.));c=mix(c,vec3(.60)*(amb.rgb+sunC.rgb*.35*s),min(.92,white_+foam*.9));c=mix(c,space*(amb.rgb+sunC.rgb*sun.y*s),.92*smoothstep(180.,900.,d)*smoothstep(2.2,.9,dep));o=vec4(screen(fogged(c,v)),1.);return;}          // small creeks under trees: from far away as the satellite sees them
 float dry;vec3 k=meadow(p,dry);float wood=B.x,rough=.9;vec4 R1=vec4(.5),R2=R1;{float m=smoothstep(.10,.30,steep);if(m>.01){R1=tap(rockT,p.yx/620.,px.yx/620.,pz.yx/620.,9.);R2=tap(rockT,p.yx/170.,px.yx/170.,pz.yx/170.,9.);vec2 e=-n.xz/n.y+m*((R1.xy-.5)*3.69+(R2.xy-.5)*3.36);n=normalize(vec3(-e.x,1.,-e.y));}}
 float soft_=(n1.r-.5)*.30*mid+(n2.g-.5)*.30*exp(-d/170.)+(n3.g-.5)*.62*exp(-d/38.),grain=soft_,grit=soft_+(n3.r-.5)*.12*near;k*=(1.+grain)*mix(vec3(1.),lawn,.85)*far_;
 float leaf=.55+.75*n1.g+.35*(n0.b-.5);vec3 forest=vec3(.030,.052,.017)*leaf;k=mix(k,mix(mix(mix(mix(vec3(.058,.047,.026),vec3(.050,.066,.022),smoothstep(.42,.62,n2.r*.5+n1.b*.5)),vec3(.105,.070,.028),smoothstep(.56,.70,n2.b*.6+n1.r*.4)*.8)*(1.+grain)*(d<300.?mix(pics(3.,p,2.6,px,pz,pick),vec3(1.),smoothstep(120.,300.,d)):vec3(1.)),forest,.35+.4*smoothstep(150.,900.,d)),forest,smoothstep(far3*.75,far3,d)),smoothstep(.15,.65,wood));if(wood>.3&&d>far3*.75)n=normalize(n+vec3(n1.r-.5,0.,n1.b-.5)*.55*wood);
 float alt=w.y+260.*(n0.r-.5)+90.*(n1.r-.5);k=mix(k,vec3(.120,.118,.058)*(1.+grain)*lawn*far_,smoothstep(1500.,1900.,alt)*.8);
 float slope=smoothstep(.045,.16,steep+.05*(n1.g-.5))*(1.-smoothstep(.5,.8,wood));if(slope>.03&&steep<.40)k=mix(k,vec3(.125,.120,.062)*pics(7.,p,72.,px,pz,n0.a),slope*.85);   // grass between stones, from the air
 float green=clamp((space.g-max(space.r,space.b)*1.01)/max(space.g,.01)*7.,0.,1.),white=smoothstep(.20,.30,min(space.r,min(space.g,space.b))+.05*(n1.r-.5)+.03*(n2.r-.5));
 float steep2=1.-n.y,rock=clamp(smoothstep(.17,.33,steep+.16*(n0.g-.5)+.12*(n1.g-.5)+.18*(steep2-steep)+.10*(R2.b-.5)),0.,1.);
 rock=max(rock*(1.-.55*green*(1.-smoothstep(.3,.5,steep))),smoothstep(.35,.75,1.-green+.5*(n1.g-.5)+.35*(n2.b-.5)*mid)*smoothstep(.055,.10,dot(space,vec3(.333)))*(1.-smoothstep(.2,.6,wood))*max(smoothstep(.04,.14,steep),smoothstep(500.,800.,w.y)));          // bare flat ground low down is soil, not rock
 if(rock>.004){float layer=w.y+30.*(n0.r-.5)+9.*(R1.b-.5),band=.5+.5*sin(layer*.21+3.*sin(layer*.047));
  // photos of cliffs, thrown on from the side and from above, close up and on a large scale
  vec3 a=pow(abs(n),vec3(7.));a/=a.x+a.y+a.z;vec3 vx=dFdx(w),vz=dFdy(w),face=vec3(0.),big=vec3(0.);float sum=0.;float close_=exp(-d/420.);
  for(int i=0;i<3;i++){float z=i==0?a.x:i==1?a.y:a.z;if(z<.22)continue;sum+=z;vec2 q=i==0?w.zy:i==1?w.xz:w.xy,gx=i==0?vx.zy:i==1?vx.xz:vx.xy,gy=i==0?vz.zy:i==1?vz.xz:vz.xy;big+=z*pics(1.,q,130.,gx,gy,n0.r);if(close_>.05)face+=z*pics(0.,q,21.,gx,gy,n0.b);}
  big/=sum;face=close_>.05?mix(vec3(1.),face/sum,close_):vec3(1.);
  vec3 stone=mix(vec3(.105,.100,.097),vec3(.235,.220,.200),clamp(.34*R1.b+.40*R2.b+.18*band*smoothstep(.2,.5,steep2)+.30*(n0.b-.5)+.10,0.,1.))*mix(vec3(1.),big,.80)*face;stone=mix(stone,stone*vec3(1.13,.97,.80),smoothstep(.5,.75,n0.a));
  stone*=mix(1.,.42+1.12*R2.a,.85)*mix(1.,.55+.88*R1.a,.8)*(1.+soft_*.8);float scree=smoothstep(.62,.38,steep2)*smoothstep(.55,.30,R2.b);stone=mix(stone,vec3(.185,.175,.160)*pebble*(1.+grit)*(.8+.4*n1.r),scree*.7);k=mix(k,stone,rock);}
 {                                                          // the light and dark of the textures, the colour of the photo from space
  float ref=mix(mix(.098,.034,smoothstep(.15,.65,wood)),.172,rock),fine_=clamp(dot(k,vec3(.333))/ref,.35,1.7);vec3 c=space*1.12*mix(1.,fine_,.90);c=mix(c,vec3(dot(c,vec3(.33)))*vec3(1.10,1.06,.70),.42*green*exp(-d/900.));k=mix(c,k,.55*exp(-d/220.)*smoothstep(.2,.6,wood));
  float mead=green*(1.-rock)*(1.-smoothstep(.15,.5,wood))*(1.-smoothstep(.2,.32,steep));if(mead>.02&&d<1500.){float T=tall(p);vec2 bl=bloom(p);k*=mix(1.,mix(1.14,.80,T)*(.94+.12*n2.b),mead*exp(-d/600.));k=mix(k,vec3(dot(k,vec3(.333)))*vec3(1.42,1.16,.58),mead*.34*smoothstep(.5,.9,T)*(1.-.6*B.w)*exp(-d/700.));
   float dots=smoothstep(.60,.74,n2.a*.6+n3.g*.4)*bl.x*B.z*mead*smoothstep(10.,60.,d)*exp(-d/380.);vec3 fl=bl.y<.28?vec3(.45,.07,.28):bl.y<.45?vec3(.62,.42,.03):bl.y<.62?vec3(.13,.11,.40):bl.y<.80?vec3(.58,.58,.52):vec3(.55,.09,.04);k=mix(k,fl,dots*.45);}}          // high and low grass, flowers from further away
 float snow=0.,gloss=0.,ploughed=0.,loose=.16*smoothstep(.30,.12,steep);
 if(white>.01){float z=white*smoothstep(.62,.44,steep2);vec3 c=vec3(.66,.69,.74)*(.74+.80*dot(space,vec3(.333))/.356*.36+.10*(n0.g-.5))*(1.+soft_*.35);k=mix(k,c,z);snow=z;gloss=max(gloss,z*.22);}
 // banks of rivers and lakes, from photos: cobbles, fine gravel, damp sand and mud lie in patches, stones stick out of the sand, wet and dark at the water, then bare earth before the grass begins
 float shoreH=0.,shoreW=0.;
 if(deep<4.2&&n.y>.80){float wide_=banks(p),x=deep+.34*(n1.g-.5)+.22*(n2.r-.5)*mid,sh=smoothstep(wide_*.55,wide_*1.15+.12,x);
  if(sh<1.){vec4 z=texture(noiseT,p/61.+.77),y=texture(noiseT,p/17.+.21);float wet=smoothstep(.42,.03,deep+.10*(n2.g-.5)),f=exp(-d/420.),stony=z.r*.62+y.g*.38+.10*smoothstep(.2,1.2,x),sandy=z.g*.6+y.b*.4;
   vec3 g_=vec3(.172,.150,.121)*mix(vec3(1.),pics(12.,p,1.5,px,pz,pick),f),b_=g_;float hi=dot(g_,vec3(.33))/.148;
   float m=smoothstep(.50,.60,sandy+.05*(n3.r-.5));if(m>.01){vec3 c=vec3(.142,.120,.083)*mix(vec3(1.),pics(14.,p,2.2,px,pz,pick),f)*(1.+.10*sin(deep*46.+n1.b*9.)*mid*(1.-wet));b_=mix(b_,c,m);hi=mix(hi,1.,m);}          // sand, with the fine lines that falling water leaves
   m=smoothstep(.57,.47,z.b*.6+y.r*.4)*smoothstep(1.1,.2,x);if(m>.01){vec3 c=vec3(.074,.060,.042)*mix(vec3(1.),pics(13.,p,2.4,px,pz,pick),f);b_=mix(b_,c,m*.9);hi=mix(hi,.8,m);}          // mud in quiet corners
   m=smoothstep(.40,.56,stony);if(m>.01){vec3 q=mix(vec3(1.),pics(11.,p,2.1,px,pz,pick),f);float l=dot(q,vec3(.33)),on=smoothstep(.0,.30,m*1.45-.75+.42*(l-.75)*f+.30*(1.-f));b_=mix(b_*(1.-.35*on*(1.-on)*4.*f),vec3(.158,.142,.120)*q,on);hi=mix(hi,l,on);}          // cobbles
   b_=mix(b_,space*(b_/.135),.22)*(.80+.42*n1.b)*(1.+.5*grit);
   b_*=1.-.50*wet;b_=mix(b_,vec3(.050,.040,.026),.62*exp(-pow((deep-.46-.25*(n1.r-.5))/.05,2.))*smoothstep(.40,.60,n2.g)*mid);b_=mix(b_,vec3(.060,.048,.031),.5*exp(-pow((deep-.80-.3*(n1.b-.5))/.06,2.))*smoothstep(.45,.62,n2.b)*mid);          // lines of twigs and leaves from higher water
   vec3 earth=vec3(.092,.074,.049)*mix(vec3(1.),pics(13.,p,2.4,px,pz,pick),f);float e_=smoothstep(.0,.42,sh+.30*(n3.g-.5)*near+.24*(n2.b-.5)*mid),g2=smoothstep(.42,.80,sh+.40*(lawn.g-1.)*near+.34*(n2.r-.5)*mid);
   float keep_=1.-white;b_=mix(mix(b_,earth,e_),k,g2);k=mix(k,b_,keep_);shoreW=(1.-g2)*keep_*near;shoreH=hi;gloss=max(gloss,wet*.42*keep_);rock*=1.-.8*shoreW;}}
 vec3 bump=vec3(n2.r-.5,0.,n2.b-.5)*.55*exp(-d/170.)+vec3(n1.b-.5,0.,n1.r-.5)*.35*mid*(.4+rock*.8);
 if(d<140.){float h=mix(dot(mix(lawn,pebble,rock),vec3(.33)),shoreH*1.15,shoreW);vec3 vx=dFdx(v),vz=dFdy(v),r1=cross(vz,n),r2=cross(n,vx);float q=dot(vx,r1);vec3 g=(dFdx(h)*r1+dFdy(h)*r2)*sign(q)/max(abs(q),1e-6)*.02;bump-=g/(1.+1.6*length(g))*near;}
 if(B.y>.02){if(road){vec3 c=vec3(.25,.205,.145)*(1.+grit)*mix(vec3(1.),pebble,.8);c=mix(c,k,.55*smoothstep(.55,.2,roadE)*step(0.,.6-roadE));k=mix(c,k,smoothstep(roadW-.6,roadW+.9,roadE));}
  for(int i=0;i<8;i++){vec2 q=p-sa[i].xy;if(dot(q,q)>(sb[i].x+75.)*(sb[i].x+75.))continue;q=vec2(dot(q,sa[i].zw),dot(q,vec2(-sa[i].w,sa[i].z)));vec2 e=abs(q)-sb[i].xy;if(max(e.x-60.,e.y-14.)>0.)continue;float kind=sb[i].z,hard=step(kind,.5),edge=max(e.x,e.y)+(hard>.5?0.:(n1.r-.5)*3.5+(n2.r-.5)*1.6);vec3 c=sc[i].rgb;
   k=mix(k,mix(k,vec3(.098,.118,.045)*(1.+grain),.7),smoothstep(9.,5.,max(e.x-26.,e.y))*(1.-hard)*step(kind,1.5)); // mown edge
   if(kind<.5){c*=.85+.35*n1.g*.6+.25*n2.r;float cl=step(abs(q.y),.32)*step(fract(q.x/40.),.5)*step(e.x,-40.),bar=step(-28.,e.x)*step(e.x,-8.)*step(.42,fract(q.y/2.4))*step(e.y,-1.2),side=step(-.7,e.y)*step(e.y,-.3);c=mix(c,vec3(.72,.72,.69)*(.8+.3*n2.g),max(max(cl,bar),side)*.92);c=mix(c,vec3(.04),.5*exp(-pow((abs(q.y)-1.6)/1.1,2.))*exp(-pow((abs(q.x)-sb[i].x*.72)/90.,2.)));}
   else{c=mix(c,k,kind<2.5?.72:.45);if(sb[i].w>2.5)c*=(1.+grit)*mix(vec3(1.),pics(sb[i].w,q,sb[i].w>5.5?9.:3.2,vec2(dot(px,sa[i].zw),dot(px,vec2(-sa[i].w,sa[i].z))),vec2(dot(pz,sa[i].zw),dot(pz,vec2(-sa[i].w,sa[i].z))),pick),exp(-d/300.));else c*=(1.+grain)*lawn;float rut=exp(-pow((abs(q.y+(n0.r-.5)*2.)-1.15)/.32,2.));c*=1.-.26*rut*(kind>1.5?1.:.5);if(kind>3.5){float puddle=smoothstep(.60,.68,n1.g+.10*rut);c*=1.-.35*puddle;gloss=max(gloss,puddle*.9);}if(kind>.9&&kind<1.5)c*=.94+.10*step(.5,fract(q.y/6.));}
   if(kind<.5&&max(e.x,e.y)<-1.2)ploughed=.70;float in_=1.-smoothstep(-1.2,hard>.5?-1.15:.8,edge);k=mix(k,c,in_);loose=mix(loose,kind<.5?0.:kind<1.5?.12:kind<2.5?.2:sb[i].w>5.5?.75:.45,in_);bump*=1.-in_*(hard>.5?.92:.35);rock*=1.-in_;}}
 if(amb.w>.01){float c=amb.w*(1.-ploughed)*smoothstep(.62,.40,steep2-.12*(R2.b-.5)),z=smoothstep(.02,.35,c*1.25-.42*(1.-n1.g)*(1.-c*.75)-.26*lawn.g*(1.-c*.8)-.25*smoothstep(.2,.6,wood)*(1.-c*.6));float old=snow;snow=max(snow,z);k=mix(k,vec3(.70,.74,.81)*(.94+.10*n1.r+(n2.g-.5)*.10*near)*(1.-.30*smoothstep(.3,.7,wood)),z);{float a=top.w,s=texture(noiseT,vec2(dot(p,vec2(cos(a),sin(a)))/19.,dot(p,vec2(-sin(a),cos(a)))/5.5)).r-.5,t=texture(noiseT,vec2(dot(p,vec2(cos(a),sin(a)))/3.4,dot(p,vec2(-sin(a),cos(a)))/1.1)).g-.5;bump=mix(bump,vec3(s*1.2*exp(-d/260.)+t*.5*near+(n1.r-.5)*.5*mid,0.,s*.8*exp(-d/260.)+(n1.b-.5)*.5*mid),z*.85);}gloss=max(gloss*(1.-z),z*.12);k=mix(k,vec3(.36,.39,.42),ploughed*.5*amb.w);}
 if(gnd.w>.01){vec2 a=vec2(cos(top.w),sin(top.w)),q=vec2(dot(p,a)-sunC.w*1.0,dot(p,vec2(-a.y,a.x)));q.y+=(n0.r-.5)*9.+(n1.r-.5)*.8;float r=texture(noiseT,q/vec2(70.,7.)).r*.6+texture(noiseT,(q-vec2(sunC.w*.25,0.))/vec2(26.,2.2)).g*.4;k=mix(k,vec3(.86,.89,.94),gnd.w*smoothstep(.42,.85,r)*(.50+.25*step(.5,ploughed))*exp(-d/900.));}
 float dent=0.;if(marks.z>0.&&d<150.){vec2 t=abs(p-marks.xy);if(max(t.x,t.y)<96.){vec2 q=p/204.8;float e=1./2048.,a=texture(trackT,q.yx).r-.502,f=exp(-d/60.),much=max(snow,loose)*f;vec2 g=vec2(texture(trackT,q.yx+vec2(0.,e)).r-a,texture(trackT,q.yx+vec2(e,0.)).r-a)-.502;dent=clamp(-a*2.4,0.,1.)*much;bump.xz=bump.xz*(1.-.7*dent)-g*7.*much;k*=1.-dent*mix(.50,.30,snow)+clamp(a*3.,0.,1.)*.10*much;}}
 k*=1.-.24*fog.z*(1.-snow);gloss=max(gloss,fog.z*.45*smoothstep(.5,.72,n1.b)*exp(-d/130.));n=normalize(n+bump);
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
/* trees: pictures of scanned firs on two flat planes that turn towards the viewer, about the trunk and up and down. i: place and size, j: -, turn, tint.
   There is a picture for each of four heights to look from. The two planes carry the two that fit best, so one turns into the other while the aircraft climbs. For the shadows the same planes turn to the sun.
   rng: reach, sway, 1 = shadow, how far both planes are drawn. fit: a frame with five corners for each picture: half width at the foot and at the widest place, how high that is, how high the point is; foot: where it starts */
const TREE_V = HEAD + `
layout(location=3) in vec4 i;layout(location=4) in vec3 j;uniform vec4 rng,fit[64],kinds;uniform float foot[64];uniform float tall,many;out vec3 uv,v;out float tint,much,ahead;flat out vec3 side,rise,back;
void main(){vec3 c=i.xyz-eye.xyz;float s=i.w,d=length(c.xz),r1=fract(j.y*7.3+j.z*3.1),r2=fract(j.y*3.7+j.z*11.9);gl_Position=vec4(0.,0.,2.,1.);uv=v=vec3(0.);tint=j.z;much=1.;ahead=0.;side=rise=back=vec3(0.,1.,0.);
 bool dark=rng.z>.5;if(d>rng.x*(dark?1.:.55+.45*r1))return;vec3 b=dark?sun.xyz:-c-vec3(0.,s*.45,0.);vec2 h=normalize(b.xz+vec2(1e-4,0.));float l=degrees(atan(b.y,length(b.xz)));l=clamp(l<60.?l/30.:2.+(l-60.)/28.,0.,3.);
 int second=gl_VertexID/9,q=gl_VertexID-second*9;float f=fract(l),lay=floor(l);if(dark||d>rng.w){if(second>0)return;lay=min(3.,floor(l+.25+.5*r2));}else{much=min(1.,second>0?(f-.2)/.3:(.8-f)/.3);if(much<=0.)return;lay=min(3.,lay+float(second));}
 float u=radians(lay>2.5?88.:lay*30.);bool dead=many<.5&&kinds.y>kinds.x&&fract(r1*17.3+r2*5.1)<.025+.20*smoothstep(.80,1.,sin(i.x*.0090+2.*sin(i.z*.0061))*sin(i.z*.0083+1.7*sin(i.x*.0047)));float at_=many>.5?floor(r1*5.999)+6.*lay+kinds.z:(dead?kinds.x+floor(r1*.9999*(kinds.y-kinds.x)):floor(r1*.9999*kinds.x))+kinds.y*lay;vec4 g=fit[int(at_+.5)];          // single dead trees everywhere, more of them in some places
 vec2 e=vec2(q==1||q==3||q==4||q==7?1.:q==8?0.:-1.,q==2||q==4||q==5||q==6||q==7?1.:q==8?2.:0.);float y=e.y<.5?foot[int(at_+.5)]:e.y<1.5?g.z:g.w,x=e.x*(e.y<.5?g.x:g.y);e.y=clamp(y,0.,1.);          // many: a group of four trees, on a picture twice as wide
 side=vec3(h.y,0.,-h.x);back=vec3(h.x*cos(u),sin(u),h.y*cos(u));rise=vec3(-h.x*sin(u),cos(u),-h.y*sin(u));float turn=r2>.5?1.:-1.;uv=vec3(.5+x*turn,1.-y,at_);
 v=c+vec3(0.,s*.49,0.)+(side*x*kinds.w*(.5+.5*many)+rise*(y-.5))*tall*s;ahead=max(0.,-dot(v-c-vec3(0.,s*.49,0.),sun.xyz))+.8+.14*s;v.x+=e.y*e.y*s*rng.y*sin(eye.w*1.7+i.x*.13+i.z*.17);side*=turn;gl_Position=(dark?shB:VP)*vec4(v,1.);}`;
const FEW = LIGHT.replace('float grainy', '#define TAPS 2\nfloat grainy');          // for leaves and needles: less work, the picture is made of many of them
const TREE_F = HEAD + FEW + `
in vec3 uv,v;in float tint,much,ahead;flat in vec3 side,rise,back;out vec4 o;uniform mediump sampler2DArray firT,firN;
void main(){float d=length(v),far=smoothstep(60.,500.,d);vec4 t=texture(firT,uv,-.8*far);float a=clamp((t.a-mix(.40,.34,far))/max(fwidth(t.a),.0001)+.5,0.,1.)*much;if(a<.03)discard;vec3 q=texture(firN,uv).rgb,w=v+eye.xyz,e=v/d;q.xy=q.xy*2.-1.;vec3 n=normalize(side*q.x+rise*q.y+back*sqrt(max(.04,1.-dot(q.xy,q.xy))));
 vec4 z4=texture(noiseT,w.xz/9.+w.y/7.);float open=q.z*mix(1.,mix(.22,1.12,smoothstep(.80,.18,uv.y)),.30+.70*far),deep=mix(1.,(.62+.38*tint)*(tint*tint),far),green=smoothstep(.0,.03,t.g-t.r*.92);vec3 c=mix(t.rgb,vec3(dot(t.rgb,vec3(.3,.6,.1))),.24*green)*mix(vec3(.72),vec3(.43,.49,.60)*tint*deep*(.86+.28*z4.r),green);{float y=dot(c,vec3(.3,.6,.1)),k=mix(1.,.050/max(y,.050)+.10,green);c*=k;y*=k;c=mix(c,mix(c,vec3(y),.18)*vec3(.94,.98,.84),green);}          // the light tips keep a deep green, as real firs do
 c=mix(c,vec3(.74,.79,.86),amb.w*.88*smoothstep(.42,.80,open*.55+n.y*.45+(z4.g-.5)*.4));
 vec3 at=v+sun.xyz*ahead;far2=90000.;          // measured in front of the tree's own shadow plane
 float s=sunlit(at,w,n)*(.20+.80*open),l=max(0.,dot(n,sun.xyz)*.80+.20),thr=(pow(max(0.,dot(e,sun.xyz)),4.)*1.1+.16*max(0.,-dot(n,sun.xyz)))*green*.34;
 vec3 z=c*(sunC.rgb*l*s*1.0+mix(gnd.rgb,amb.rgb,n.y*.5+.5)*(.12+.95*open)+lamps(v,n))+c*vec3(1.15,1.02,.55)*sunC.rgb*thr*s;o=vec4(screen(fogged(z,v)),a);}`;
const TREED_F = `#version 300 es
precision highp float;in vec3 uv;uniform mediump sampler2DArray firT;void main(){if(texture(firT,uv).a<.4)discard;}`;
/* what grows and lies on the ground near the camera. rng: kind, reach, sway, size. Kinds: 0 grass, 1 flowers in spikes, 2 flat flowers, 3 bushes, 4 stones, 5 fallen trunks, 6 grass further away, 7 ferns and berry plants.
   Plants are pictures of scanned ones on two crossed planes (LEAF_V), stones and trunks are solid (BLADE_V).
   Each plant keeps its place on the ground; the infrared of the satellites (matB: b growth, a water) and the photo decide whether it stands there and how tall it is */
/* First every plant decides once where it stands, how large it is and its colours (PLACE_V, one point per plant, kept in a list). Then its corners only read that list (BLADE_V). size 0 = does not grow here */
const PLACE_V = HEAD + GROUND + STRIPS + 'uniform sampler2D noiseT;' + GRASS + `
layout(location=3) in vec4 i;uniform vec4 rng;uniform vec3 size[24];out vec4 P1,P2,P3,P4;          // P3 of a plant: which picture, width, how dry, how much it takes the colour of the photo
void main(){gl_Position=vec4(0.,0.,2.,1.);float R=rng.y,kind=rng.x,h=i.w,r1=fract(i.z*57.31+h*3.7),r2=fract(i.z*13.17+h*91.7);vec2 p=mod(i.xy-eye.xz,2.*R)-R+eye.xz;float d=length(p-eye.xz),s=0.,k=0.,w=0.;P1=P2=P3=vec4(0.);P4=vec4(i.zw,0.,0.);if(d>R)return;
 vec4 A=textureLod(matA,muv(p),0.),B=textureLod(matB,muv(p),0.),Q=textureLod(mapT,(p-MID).yx/32768.+.5,0.);vec3 space=Q.rgb*Q.rgb*.30;vec2 nxz=(A.xy*255.-128.)/127.;
 float deep=level(Q.a),steep=1.-sqrt(max(.05,1.-dot(nxz,nxz))),green=clamp((space.g-max(space.r,space.b)*1.01)/max(space.g,.01)*7.,0.,1.),lum=dot(space,vec3(.333)),wood=B.x,fade=1.-smoothstep(R*.62,R,d),snow=1.-smoothstep(.1,.6,amb.w),strip=1.,edge=0.,ice=smoothstep(.20,.27,min(space.r,min(space.g,space.b)));
 if(B.y>.01)for(int g=0;g<8;g++){vec2 e=p-sa[g].xy;e=abs(vec2(dot(e,sa[g].zw),dot(e,vec2(-sa[g].w,sa[g].z))))-sb[g].xy;float m=max(e.x,e.y);if(m<0.)strip=sb[g].z>.9&&sb[g].z<1.2?.22:sb[g].z>1.2&&sb[g].z<2.5?.42:0.;else if(m<9.)strip=min(strip,.5);if(m<9.)edge=1.;}
 float T=tall(p),grow=B.z;float bank_=.22+3.4*pow(clamp(texture(noiseT,p/140.+.31).r*.7+texture(noiseT,p/47.).r*.45-.16,0.,1.),2.);bool open_=deep<bank_*(.80+.45*r2);vec2 bl=bloom(p);
 if(kind<.5||kind>5.5&&kind<6.5){                            // grass
  bool far=kind>5.5;float shade=smoothstep(.2,.6,wood),arid=(1.-green)*smoothstep(.17,.09,lum)*(1.-shade);float reed=smoothstep(.50,.62,texture(noiseT,p/67.+.44).g*.7+texture(noiseT,p/19.).r*.3)*smoothstep(1.3,.5,deep)*step(steep,.14)*(1.-shade)*smoothstep(.08,.35,grow+.3*green);if(deep<mix(.30,-.30,reed)||open_&&reed<.3&&h>.05||steep>.36||h*.9>green*1.25+grow*.4-.42*shade+.34*arid+1.2*reed)return;float dry=max(smoothstep(.50,.80,r2*.45+.55*T)*(1.-.6*B.w),arid),wild=T*(.45+.75*grow);
  k=arid>.4||dry>.55&&r1>.72?4.+step(.5,r2):(wild>.40||reed>.3)&&r1<.55+.45*reed&&strip>.9?3.:floor(r2*2.999);if(far&&T<.25&&r1<.45)return;s=(.50+.85*wild+.35*h)*(1.-.45*shade)*(1.-.3*arid)*(k>2.5?.85:1.)*(far?1.15*smoothstep(R*.10,R*.24,d):1.);w=size[int(k)].x*(.85+.45*h)*(far?1.10*min(1.1,1.25*s*strip):.60*min(1.,1.1*s*strip+.12));s*=size[int(k)].y*strip*fade*snow;P3.z=dry*(1.-.6*reed);P3.w=.70;s*=1.+.75*reed;}
 else if(kind<2.5){                                          // flowers of these mountains. In spikes: fireweed, lupine, paintbrush. Flat: arnica, white ones, aster
  if(deep<.35||open_&&r1>.06||steep>.34||edge>.5||h>bl.x*(.16+.62*grow)*(1.-smoothstep(.3,.6,wood))||green<.08)return;float c=fract(bl.y+.10*(r2-.5));if(kind<1.5)k=c<.40&&(B.w<.45||ground(p)<550.)?6.:c<.72?7.:8.;else k=c<.45?9.:c<.78?10.:11.;s=(.50+.50*r1)*fade*snow;w=size[int(k)].x*(.6+.4*r2);s*=size[int(k)].y;P3.w=.55;}
 else if(kind>6.5){                                          // ferns and berry plants: under the trees, at their edge and on damp slopes
  if(deep<.5||open_||edge>.5||steep>.5)return;float want=(.12*green*grow+.75*smoothstep(.10,.45,wood)+.35*smoothstep(.45,.8,B.w)*green)*smoothstep(.28,.52,texture(noiseT,p/23.+.15).r);if(h>want)return;k=(texture(noiseT,p/61.+.8).b>.5?14.:12.)+step(.5,r2);s=(.75+.6*r1)*fade*snow;w=size[int(k)].x*(.75+.5*r1);s*=size[int(k)].y;P3.w=.50;}
 else if(kind<3.5){                                          // bushes: willow and alder where it is damp, at the edge of the forest and on steep green slopes
  if(deep<.5||open_&&r2>.12||edge>.5)return;float in_=smoothstep(.12,.45,wood),want=.75*in_*smoothstep(.36,.60,texture(noiseT,p/37.+.55).r)+(1.-in_)*green*grow*(.05+.45*smoothstep(.3,.7,B.w)*smoothstep(.45,.75,T)+.55*smoothstep(.04,.25,wood)*(1.-smoothstep(.55,.85,wood))+.45*smoothstep(.05,.18,steep));if(r1>want)return;float sort_=texture(noiseT,p/83.+.3).g*.62+.38*fract(r2*7.7+h*3.1)+.10*(1.-in_)*(.5-r2);k=sort_<.34||in_<.3&&sort_<.52?16.+step(.5,r2):sort_<.44?18.:sort_<.52?23.:sort_<.60?20.+step(.5,r2):sort_<.70?19.:22.;          // willow, red huckleberry, salal, young firs, golden and grey shrubs: each kind keeps together
  s=(.45+.75*h*h)*(1.-.25*in_*step(k,17.5))*fade*mix(1.,snow,.5);w=size[int(k)].x*s*(.85+.4*r2);s*=size[int(k)].y;P3.w=k>17.5?.12:.50;}
 else if(kind<4.5){                                          // stones: on bare ground, on river banks, at the foot of cliffs, and single ones in the meadows
  if(edge>.5||deep<-.55)return;float bank=smoothstep(2.2,.2,deep),bare=(1.-green)*smoothstep(.05,.10,lum)*(1.-smoothstep(.2,.6,wood)),near=texture(noiseT,p/53.+.6).g,want=(.05+.80*bare+.75*bank+.55*smoothstep(.08,.22,steep))*smoothstep(.34,.68,max(near,bank*(.36+.45*texture(noiseT,p/29.+.2).r)))*(1.-ice)+.02;if(r1>want)return;
  s=rng.w*(.07+.85*pow(h,mix(5.,9.,bank)))*(1.-smoothstep(R*.75,R,d))*(1.-.5*amb.w);P3=vec4(bank,want,deep,0.);}
 else{                                                       // fallen trunks in the forest: the ground under both ends
  float drift=smoothstep(1.5,.7,deep)*smoothstep(.52,.62,texture(noiseT,p/83.+.9).r)*step(steep,.2);if(edge>.5||deep<.12||deep<.6&&drift<.3||wood<.22&&r1>.85*drift||r1>.75)return;float t=i.z*6.283,len=1.4+3.2*h*h+1.2*r2;vec2 e=vec2(cos(t),-sin(t))*len;float g=ground(p);P3=vec4(ground(p-e)-g,ground(p+e)-g,0.,0.);s=1.-smoothstep(R*.75,R,d);}
 if(kind<3.5||kind>5.5)P3.xy=vec2(k,w);P1=vec4(p.x,ground(p)+crag(p,2.),p.y,s);P2=vec4(space,B.w);}`;
const PLACE_F = `#version 300 es
precision highp float;out vec4 o;void main(){o=vec4(0.);}`;
const BLADE_V = HEAD + `
layout(location=0) in vec3 a;layout(location=1) in float part;layout(location=3) in vec4 P1;layout(location=4) in vec4 P2;layout(location=5) in vec4 P3;layout(location=6) in vec4 P4;uniform vec4 rng;out vec3 v,k,nn;out float up;
void main(){float s=P1.w,kind=rng.x;v=vec3(0.,1e6,0.);k=v;nn=vec3(0.,1.,0.);up=0.;gl_Position=vec4(0.,0.,2.,1.);if(s<=.001)return;
 float h=P4.y,r1=fract(P4.x*57.31+h*3.7),r2=fract(P4.x*13.17+h*91.7),t=P4.x*6.283,q=cos(t),r=sin(t);vec2 p=P1.xz;vec3 l,space=P2.rgb;
 if(kind<4.5){float bank=P3.x,want=P3.y,deep=P3.z;float w=1.+.24*sin(dot(a,vec3(2.3,1.9,2.7))+P4.x*41.)+.10*sin(dot(a,vec3(-5.1,6.3,4.7))+h*57.);l=a*w*(1.-.35*bank*(w-1.));l*=vec3(1.,.62+.30*r2,.70+.30*r1);l=vec3(q*l.x+r*l.z,l.y+.12,-r*l.x+q*l.z)*s;nn=vec3(0.);
  k=mix(mix(vec3(.118,.112,.104),vec3(.215,.200,.175),r2),space*1.15,.40)*(.80+.4*h);k=mix(k,vec3(.105,.120,.050),.5*step(.62,r1/max(want,.01))*smoothstep(.1,.8,a.y)*P2.w);k*=1.-.35*smoothstep(.12,-.15,deep);k=mix(k,vec3(.62),amb.w*.8*smoothstep(.2,.7,a.y));}
 else{float len=1.4+3.2*h*h+1.2*r2,w=(.09+.13*r2)*(1.-.35*(a.x*.5+.5))*s,b=a.x*len;vec2 o=vec2(q,-r)*b;l=vec3(o.x+r*a.z*w,mix(P3.x,P3.y,a.x*.5+.5)+w*(.72+a.y),o.y+q*a.z*w);nn=2.*normalize(vec3(r*a.z,a.y+1e-4,q*a.z));k=mix(vec3(.070,.052,.038),vec3(.125,.115,.100),r2*r2)*(.8+.4*r1);k=mix(k,vec3(.048,.066,.018),.75*step(.35,fract(h*7.3))*smoothstep(-.1,.8,a.y));k=mix(k,vec3(.62),amb.w*.85*smoothstep(.2,.8,a.y));}
 v=P1.xyz+l-eye.xyz;up=kind>3.5&&kind<4.5?smoothstep(-.05,.45,a.y):a.y;gl_Position=VP*vec4(v,1.);}`;
const LEAF_V = HEAD + `
layout(location=3) in vec4 P1;layout(location=4) in vec4 P2;layout(location=5) in vec4 P3;layout(location=6) in vec4 P4;uniform vec4 rng;uniform vec3 size[24];out vec3 uv,v,tone,nn;out float take,mean;
void main(){float s=P1.w;gl_Position=vec4(0.,0.,2.,1.);uv=v=tone=vec3(0.);nn=vec3(0.,1.,0.);take=0.;mean=1.;if(s<=.004)return;
 int q=gl_VertexID%6;vec2 e=vec2(q==1||q==3||q==4?.5:-.5,q==2||q==4||q==5?1.:0.);float t=P4.x*6.283+(gl_VertexID>5?1.571:0.);vec3 c=P1.xyz-eye.xyz,x=vec3(cos(t),0.,sin(t)),n=vec3(-x.z,0.,x.x);float d=length(c);vec3 b=-c/max(d,.01);if(dot(n,b)<0.)n=-n;
 float lean=smoothstep(.45,1.,b.y)*.38;vec3 up=normalize(vec3(0.,1.,0.)-n*lean);          // seen from above the planes lie back, so that they never show their edge
 v=c+x*e.x*P3.y+up*e.y*s;v.y-=.03;float sway=rng.z*(rng.x>2.5&&rng.x<3.5?.25:.8)*e.y*s;v.xz+=sway*vec2(sin(eye.w*2.4+P1.x*.4+P1.z*.3)+.5,.4*sin(eye.w*1.7+P1.z*.5));uv=vec3(e.x+.5,1.-e.y,P3.x);
 float g1=fract(P4.x*31.7+P4.y*5.3),g2=.5+.5*sin(P1.x*.23+1.7*sin(P1.z*.17));vec3 fresh=mix(P2.rgb*vec3(.92,.90,.74),vec3(.050,.066,.024),.45)*mix(vec3(.80,.90,.86),vec3(1.12,1.00,.84),.55*g1+.45*g2);tone=mix(fresh,vec3(.128,.110,.058),clamp(P3.z*.45+.22*g2*g1,0.,1.))*(1.-.30*smoothstep(.15,.8,b.y));take=P3.w;mean=size[int(P3.x)].z;nn=normalize(vec3(0.,1.,0.)+n*.45);gl_Position=VP*vec4(v,1.);}`;
const LEAF_F = HEAD + FEW + `in vec3 uv,v,tone,nn;in float take,mean;out vec4 o;uniform mediump sampler2DArray meadT;
void main(){vec4 t=texture(meadT,uv);float d=length(v),a=clamp((t.a-mix(.38,.20,smoothstep(5.,40.,d)))/max(fwidth(t.a),.0001)+.5,0.,1.);{float q=(uv.x-.5)*2.;a*=smoothstep(.0,.05,1.-uv.y-.16*q*q+.05*sin(uv.x*61.+tone.g*300.));}if(a<.03)discard;          // the foot is round and ragged, never a straight line
 float l=dot(t.rgb,vec3(.3,.6,.1)),leaf=smoothstep(.0,.02,t.g-t.r*.80)*smoothstep(.0,.015,t.g-t.b*1.05),y=1.-uv.y;vec3 c=mix(t.rgb*mix(1.,.052/mean,.8*leaf),tone*min(l/mean,1.9)*mix(vec3(.72,.78,.80),vec3(1.10,1.02,.86),smoothstep(.0,.75,y))*.90,take*leaf);c*=mix(1.,.86+.3*fract(uv.z*.37+tone.g*90.),leaf);if(uv.z>11.5)c*=uv.z<15.5?vec3(.80,.76,.80):uv.z<17.5?vec3(1.):uv.z>19.5&&uv.z<21.5?vec3(.46,.42,.50):vec3(.72);if(uv.z>15.5)c=mix(c,vec3(.6),amb.w*.7*smoothstep(.2,.7,y));
 if(uv.z>5.5&&uv.z<11.5)c*=mix(vec3(.90)*mix(vec3(.82),vec3(1.12,1.06,1.10),fract(tone.g*733.)),vec3(1.),leaf);vec3 e=v/d;float thr=pow(max(0.,dot(e,sun.xyz)),3.)*.45*y;vec3 z=lit(c,nn,v,v+eye.xyz,0.,.50+.50*y)+c*vec3(1.15,1.08,.5)*sunC.rgb*thr*sunlit(v,v+eye.xyz,nn);o=vec4(screen(fogged(z,v)),a);}`;
const BLADE_F = HEAD + LIGHT + `in vec3 v,k,nn;in float up;out vec4 o;void main(){vec3 n=nn,c=k;if(dot(n,n)<.01){n=normalize(cross(dFdx(v),dFdy(v)));if(dot(n,v)>0.)n=-n;vec3 w=v+mod(eye.xyz,1024.);c*=.62+.42*texture(noiseT,w.xz*.31+w.y*.23).r+.34*texture(noiseT,w.zx*1.7+w.y*1.3).g;}else{if(dot(n,n)>2.){vec3 w=v+mod(eye.xyz,1024.);c*=.35+.65*texture(noiseT,vec2(dot(w.xz,vec2(.9,.4)),w.y*2.+dot(w.xz,vec2(-.4,.9)))*.55).r+.65*texture(noiseT,w.zx*2.3+w.y).g;}n=normalize(n);}o=vec4(screen(fogged(lit(c,n,v,v+eye.xyz,0.,.50+.50*up),v)),1.);}`;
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
// kinds of cloud in one layer of air: heaps with flat feet, flat sheets, and storm towers that spread out at the top like an anvil
float gloom=0.;
float dens(vec3 p,float lod,bool fine){float H=p.y-cloud.w;if(H<0.||H>low.w)return 0.;vec4 f=plan((p.xz-cloud.xy)/28800.);float c=clamp((f.r-1.+cloud.z*1.3)/.34,0.,1.),k=0.;gloom=0.;
 float flat_=clamp(more.w*2.-1.+smoothstep(.35,.65,f.a),0.,1.)*step(.01,more.w);
 if(c>0.){float h=H/lp[0].w,tall=mix(.16+(.20+.70*f.g*sqrt(f.g))*c,.46,smoothstep(.72,.97,cloud.z)*(1.-more.z)),e=H/(lp[1].w*(.7+.6*f.g));
  float heap=c*smoothstep(0.,.06,h)*(1.-smoothstep(tall*.45,tall,h))*(1.-.22*smoothstep(0.,tall,h)),sheet=min(1.,c*1.25)*smoothstep(0.,.10,e)*(1.-smoothstep(.55,1.,e))*.92;k=mix(heap,sheet,flat_);}
 if(more.z>0.&&f.b>.05){float h=H/low.w,top_=smoothstep(.72,.86,h),edge=mix(mix(.30,.50,smoothstep(.02,.60,h)),.10+.5*smoothstep(.93,1.,h),top_),t=smoothstep(edge,edge+.20,f.b)*smoothstep(0.,.02,h)*(1.-smoothstep(.90,1.,h));t*=mix(1.,.62,top_*(1.-smoothstep(.4,.7,f.b)));k=max(k,t*more.z);gloom=smoothstep(.30,.6,f.b)*(1.-smoothstep(.0,.5,h))*more.z;}
 k*=1.-.30*lp[2].w;if(k<.03)return 0.;
 vec3 q=vec3(p.x-cloud.x,p.y*(1.+.8*flat_),p.z-cloud.y);float n=textureLod(shape,q/3700.,lod).r;n=mix(n,.5*n+.5*textureLod(shape,q/1700.+.37,lod).r,max(flat_,lp[2].w*.9));float e=clamp((n-1.+k)/k,0.,1.);if(e<=0.)return 0.;
 if(fine){float m=textureLod(shape,q/mix(610.,350.,lp[2].w)+vec3(0.,-eye.w*.0015,0.),lod).g;m=mix(m,1.-m,clamp(H/170.,0.,1.))*mix(.56,.40,flat_);e=clamp((e-m)/(1.-m),0.,1.);}return e;}
float hg(float g,float m){return (1.-g*g)/pow(1.+g*g-2.*g*m,1.5);}
void main(){vec3 e=normalize(d);float scene=farness(uv,d),T=1.,tm=0.,wt=0.;
 if(run.w>0.){vec2 c=floor(gl_FragCoord.xy/8.);if(mod(c.x+c.y+run.z,2.)>.5){float a=texture(cloudB,uv*past.xy).r;vec4 w=was*vec4(e*a+shift,1.);vec2 u=w.xy/w.w*.5+.5;if(a>0.&&w.w>0.&&all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.)))&&abs(texture(cloudB,u*past.xy).g-scene)<=.2*scene){o=texture(cloudA,u*past.xy);o2=vec4(a,scene,0.,1.);return;}}}
 float b=cloud.w-eye.y,t0=0.,t1=min(scene,26000.);vec3 L=vec3(0.);
 if(abs(e.y)<1e-4)e.y=1e-4;float a0=b/e.y,a1=(b+low.w)/e.y;t0=max(0.,min(a0,a1));t1=min(t1,max(a0,a1));
 if(t1>t0&&cloud.z>.02){float N=run.x,s=max((t1-t0)/N,55.),j=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))+run.z*.618034),t=t0+s*j,mu=dot(e,sun.xyz),ph=min(2.4,.5*hg(.55,mu)+.5*hg(-.2,mu));
  for(float i=0.;i<N;i++){if(t>t1||T<.02)break;vec3 p=vec3(eye.x,eye.y,eye.z)+e*t;float lod=clamp(log2(s/70.)-.6,0.,3.),q=dens(p,lod*.5,true);
   if(q>0.){float x=q*.055*(1.-smoothstep(19000.,26000.,t)),h=clamp((p.y-cloud.w)/mix(700.,2600.,more.z),0.,1.),dark=gloom,tau=0.,l=45.;vec3 r=p;for(float k=0.;k<run.y;k++){r+=sun.xyz*l;tau+=dens(r,1.,false)*l*.060;l*=k>1.5?3.6:1.9;}
    vec3 S=sunC.rgb*1.0*ph*(.76*exp(-tau)+.24*exp(-tau*.16))*(.55+.45*min(1.,q*4.))+mix(amb.rgb*.42+gnd.rgb*.8,amb.rgb*1.15,sqrt(h))*(1.-.55*dark)*(1.-.45*smoothstep(500.,1500.,lp[1].w)*more.w*(1.-h));
    float f=exp(-x*s),g=T*(1.-f);L+=S*g;tm+=t*g;wt+=g;T*=f;}
   t+=s;}
 }
 vec4 c=vec4(0.);tm=wt>.001?tm/wt:min(8000.,max(t0,500.));if(wt>.001)c=vec4(screen(fogged(L/wt*(1.-.62*fog.w),e*tm))*wt,wt);
 // light that falls through the gaps between the clouds and past the mountains, made visible by the haze: walk along the line of sight and ask at each place whether the sun gets there
 if(past.z>0.&&sun.w>.5){float D=min(scene,17000.)/9.,t=D*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy)+17.,vec2(.06711056,.00583715)))+run.z*.618034),got=0.,all=0.;
  for(int i=0;i<9;i++){vec3 p=eye.xyz+e*t;float k=exp(-t/9000.-max(0.,p.y-past.w)/2100.),free=p.y>cloud.w+250.?1.:1.-min(1.,gaps(p)*1.15);free*=smoothstep(-30.,60.,p.y-texture(hillShade,(p.xz-vec2(3520.,4512.))/32832.+.5).r);got+=k*free;all+=k;t+=D;}
  float m=got/max(all,1e-4),much=all*D/9000.*past.z,mu=dot(e,sun.xyz);float mid=.55;          // the haze itself already holds the light of an evenly lit sky: only what is brighter or darker than that is added here
  vec3 ray=sunC.rgb*(.05+.17*min(3.,hg(.72,mu)))*max(0.,m-mid)*2.*much;float shade=.34*max(0.,mid-m)/mid*much;ray=screen(ray);ray*=smoothstep(0.,.13,max(ray.r,ray.g));c.rgb=c.rgb*(1.-shade)+ray*(1.-.75*c.a);          // faint light begins softly, without an edge
c.a+=(1.-c.a)*shade;}
 vec4 w=was*vec4(e*tm+shift,1.);vec2 u=w.xy/w.w*.5+.5;float keep=run.w;if(w.w>0.&&all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.)))){vec4 h=texture(cloudA,u*past.xy);float z=texture(cloudB,u*past.xy).g;if(abs(z-scene)>.2*scene)keep=0.;c=mix(c,h,keep);}
 o=c;o2=vec4(tm,scene,0.,1.);}`;
/* lays the clouds over the picture at full size, without spilling over the edges of mountains */
const COVER_F = HEAD + LIGHT + FARNESS + `
in vec3 d;in vec2 uv;out vec4 o;uniform sampler2D cloudA,cloudB;uniform vec4 past;uniform float flare;
void main(){float z=farness(uv,d);vec2 q=uv*past.zw-.5,f=fract(q);ivec2 b=ivec2(floor(q)),m=ivec2(past.zw)-1;vec4 s=vec4(0.);float n=0.;
 for(int i=0;i<4;i++){ivec2 k=ivec2(i&1,i>>1),p=clamp(b+k,ivec2(0),m);vec2 a=mix(1.-f,f,vec2(k));float w=a.x*a.y+.002;w*=1./(.02+abs(texelFetch(cloudB,p,0).g-z)/z);s+=texelFetch(cloudA,p,0)*w;n+=w;}o=s/n;
 if(flare>0.&&o.a>.01){vec3 e=normalize(d);float t=clamp(abs(cloud.w+300.-eye.y)/(abs(e.y)+.02),300.,20000.),a=length(bolt.xyz),r=length(cross(e,bolt.xyz))+max(0.,-dot(e,bolt.xyz))*2.,z=(t-a)/11000.,l=dot(o.rgb,vec3(.3,.5,.2))/o.a,k=fog.x*t*.5*(exp(-max(eye.y,0.)/fog.y)+exp(-max(e.y*t+eye.y,0.)/fog.y));k=1.-exp(-k);
  float g=(.95*exp(-r*r/2.6e6)+.40/(1.+r*r/1.8e7))*(.40+1.0*l)/(1.+z*z);vec3 hz=haze(e);o.rgb+=max(vec3(0.),screen(hz)-screen(max(vec3(0.),hz-vec3(.74,.82,1.)*bolt.w*.1375/(1.+a*a/3e7))))*k*o.a;o.rgb=mix(o.rgb,vec3(.84,.90,1.)*o.a,clamp(g*flare,0.,.93)*(1.-.75*k));}}`;          // lightning lights the cloud from inside, most near the strike
const MOVE = `
uniform highp sampler2D depthT;uniform vec4 lens;uniform mat4 was,ride,inBody;uniform vec3 shift,R,U,F;uniform vec4 frame_;   // near, far, part of the depth picture | frame_: height of the wheels, the aircraft is in view, how long the shutter is open, shape of the picture
float far_(float z){return 2.*lens.x*lens.y/(lens.y+lens.x-(2.*z-1.)*(lens.y-lens.x));}
vec2 before(vec2 q,float raw,out float z){vec3 e=F+(q.x*2.-1.)*R+(q.y*2.-1.)*U;bool mine=raw<=0.;z=mine?.7:far_(raw);vec3 p=e*z;if(!mine&&frame_.y>.5&&z<60.){vec3 b=(inBody*vec4(p,1.)).xyz;mine=b.x>-6.2&&b.x<2.6&&abs(b.z)<6.2&&b.y<2.2&&b.y>frame_.x;}          // the aircraft and its cabin move with themselves
 vec4 w=mine?ride*vec4(p,1.):was*vec4(p+shift,1.);return w.w>0.?w.xy/w.w*.5+.5:q;}
`;
/* joins this picture with the ones before it. Every picture is drawn shifted by a part of a point, so together they show much finer steps than one alone: smooth edges, no flicker.
   What was drawn before is moved to where it belongs now, and dropped where it no longer fits its surroundings */
const JOIN_F = `#version 300 es
precision highp float;in vec2 uv;in vec3 d;out vec4 o;uniform sampler2D sceneT,pastT;uniform vec4 part,jit;`+MOVE+`   // part: points in use | jit: shift, how much finer the result is, older pictures are there
vec3 to(vec3 c){return vec3(dot(c,vec3(.25,.5,.25)),dot(c,vec3(.5,0.,-.5)),dot(c,vec3(-.25,.5,-.25)));}vec3 of(vec3 c){float t=c.x-c.z;return vec3(t+c.y,c.x+c.z,t-c.y);}
vec4 old(vec2 u){vec2 S=vec2(textureSize(pastT,0)),p=u*S,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),m=w1+w2,t0=(c-1.)/S,t3=(c+2.)/S,t=(c+w2/m)/S;
 vec4 s=texture(pastT,vec2(t.x,t0.y))*(m.x*w0.y)+texture(pastT,vec2(t0.x,t.y))*(w0.x*m.y)+texture(pastT,t)*(m.x*m.y)+texture(pastT,vec2(t3.x,t.y))*(w3.x*m.y)+texture(pastT,vec2(t.x,t3.y))*(m.x*w3.y);float n=m.x*w0.y+w0.x*m.y+m.x*m.y+w3.x*m.y+m.x*w3.y;return max(s/n,0.);}
void main(){vec2 s=uv*part.zw+jit.xy;ivec2 c=ivec2(floor(s)),top=ivec2(part.zw)-1;vec3 sum=vec3(0.),m1=sum,m2=sum;float n=0.,best=0.,z=1.,K=2.29*mix(1.,jit.z*jit.z,.55);
 for(int i=0;i<9;i++){ivec2 k=ivec2(i%3-1,i/3-1),p=clamp(c+k,ivec2(0),top);vec3 a=to(texelFetch(sceneT,p,0).rgb);vec2 e=vec2(c+k)+.5-s;float w=exp(-K*dot(e,e));sum+=a*w;n+=w;best=max(best,w);m1+=a;m2+=a*a;if((i&1)==0)z=min(z,texelFetch(depthT,p,0).r);}
 vec3 now=sum/n;float far;vec2 u=before(uv,z,far);if(jit.w<.5||any(lessThan(u,vec2(0.)))||any(greaterThan(u,vec2(1.)))){o=vec4(max(of(now),0.),1./64.);return;}
 m1/=9.;vec3 dev=sqrt(max(m2/9.-m1*m1,0.));float fast=length((uv-u)*part.zw);vec3 box=dev*mix(1.35,1.,min(1.,fast/6.))+.0015;vec4 h=old(u);vec3 g=to(h.rgb),v=(g-m1)/box;float over=max(abs(v.x),max(abs(v.y),abs(v.z)));if(over>1.)g=m1+v*box/over;
 float seen=h.a*64.;if(over>1.)seen=min(seen,mix(seen,4.,min(1.,(over-1.)*.5)));float a=max(1./(seen+1.),mix(.055,.14,min(1.,fast/14.)))*mix(1.,max(.35,best),step(1.02,jit.z));
 o=vec4(max(of(mix(g,now,a)),0.),min(seen+1.,48.)/64.);}`;
/* the largest movement in each small square of the picture, then in the squares around it: so the blur reaches past the edges of what moves */
const SPEED_F = `#version 300 es
precision highp float;in vec2 uv;in vec3 d;out vec4 o;uniform sampler2D speedT;uniform vec4 part;`+MOVE+`   // part: size of a square, second step
void main(){vec2 v=vec2(0.);float m=0.;if(part.z>.5){ivec2 c=ivec2(gl_FragCoord.xy),S=textureSize(speedT,0)-1;for(int i=0;i<9;i++){vec2 a=texelFetch(speedT,clamp(c+ivec2(i%3-1,i/3-1),ivec2(0),S),0).xy;float l=dot(a,a);if(l>m){m=l;v=a;}}o=vec4(v,0.,1.);return;}
 for(int i=0;i<9;i++){vec2 q=clamp(uv+(vec2(i%3-1,i/3-1))*part.xy*.33,0.,1.);float z;vec2 a=(q-before(q,texture(depthT,q*lens.zw).r,z))*frame_.z;float l=dot(a,a);if(l>m){m=l;v=a;}}float l=length(v*vec2(frame_.w,1.));o=vec4(v*min(1.,.055/max(l,1e-5)),0.,1.);}`;
/* the finish: glow around bright things, a little colour, darker corners */
const GLOW_F = `#version 300 es
precision highp float;in vec2 uv;in vec3 d;out vec4 o;uniform sampler2D sceneT;uniform vec4 part,go;   // part in use, limit | direction, brightness limit
void main(){vec2 u=uv*part.xy;if(go.w>0.){vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=texture(sceneT,min(u+(vec2(i&1,i>>1)*2.-1.)*go.xy,part.zw)).rgb;c*=.25;float l=max(c.r,max(c.g,c.b));o=vec4(c*smoothstep(go.w,1.02,l),1.);return;}
 vec3 c=texture(sceneT,u).rgb*.227;float w[4]=float[4](.194,.121,.054,.016);for(int i=0;i<4;i++){vec2 k=go.xy*float(i+1);c+=(texture(sceneT,min(u+k,part.zw)).rgb+texture(sceneT,max(u-k,vec2(0.))).rgb)*w[i];}o=vec4(c,1.);}`;
/* the last step, on the finished picture, as a camera and a film lab would do it: lens, movement, glow, flare, colours.
   film: contrast, colour, warmth, hue | tone: highlights, shadows, warm lights and cool shadows, darker corners | glass: bend, colour edges, soft edges, movement | extra: flare, grain, shape of the picture, nearest thing that may blur */
const LAST_F = `#version 300 es
precision highp float;in vec2 uv;in vec3 d;out vec4 o;uniform sampler2D sceneT,glowT,speedT;uniform vec4 part,glow,look,ray,film,tone,glass,extra;`+MOVE+`   // look: night, sharpness, strength of the glow, time | ray: where the sun is, strength
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
vec3 at(vec2 q){return texture(sceneT,clamp(q*part.xy,vec2(0.),part.zw)).rgb;}
vec3 lit(vec2 q){return texture(glowT,clamp(q*glow.xy,vec2(0.),glow.zw)).rgb;}
float disc(vec2 q,vec2 c,float r,float soft){vec2 e=(q-c)*vec2(extra.z,1.);return smoothstep(r,r*soft,length(e));}
void main(){vec2 p=uv-.5;float r2=dot(p,p),n=h(gl_FragCoord.xy);vec2 q=.5+p*(1.-glass.x*(.5-r2)),x=1./(vec2(textureSize(sceneT,0))*part.xy);
 vec3 c=at(q),raw=c,a=at(q+vec2(x.x,0.)),b=at(q-vec2(x.x,0.)),e=at(q+vec2(0.,x.y)),f=at(q-vec2(0.,x.y)),lo=min(c,min(min(a,b),min(e,f))),hi=max(c,max(max(a,b),max(e,f)));c=clamp(c+(c*4.-a-b-e-f)*look.y,lo,hi);
 float side=smoothstep(.10,.42,r2);
 // movement blur as film cameras have it: along the way each point went while the shutter was open. Near things cover far ones, and edges that move melt into what is behind them
 if(glass.w>0.){float j=fract(52.9829189*fract(dot(gl_FragCoord.xy+look.w,vec2(.06711056,.00583715))));vec2 A=vec2(extra.z,1.),T=1./vec2(textureSize(speedT,0)),vm=texture(speedT,uv+(vec2(j,fract(j*7.3))-.5)*T*.9).xy;float lm=length(vm*A);
  if(lm>.0009){float zc;vec2 vc=(q-before(q,texture(depthT,q*lens.zw).r,zc))*frame_.z;float lc=length(vc*A);vc*=min(1.,.055/max(lc,1e-5));lc=min(lc,.055);float k=.0011/max(.0011,lc)*2.;vec3 s=c*k;
   for(int i=0;i<10;i++){float t=(float(i)+j)*.1-.5;vec2 e=((i&1)==1&&lc>.0009?vc:vm)*t,p=clamp(q+e,0.,1.);float zs,D=length(e*A);vec2 vs=(p-before(p,texture(depthT,p*lens.zw).r,zs))*frame_.z;float ls=min(length(vs*A),.055),g=.06*min(zs,zc)+.15;
    float w=clamp(1.-(zs-zc)/g,0.,1.)*clamp(1.-D/max(.5*ls,1e-5),0.,1.)+clamp(1.-(zc-zs)/g,0.,1.)*clamp(1.-D/max(.5*lc,1e-5),0.,1.)+2.*(1.-smoothstep(.45*ls,.55*ls,D))*(1.-smoothstep(.45*lc,.55*lc,D));s+=at(p)*w;k+=w;}c=s/k;}}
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
// the water around the aircraft: a picture of its height, one step of time ago, foam. Each step the waves run on, the floats push the water away in front and leave a hollow behind
const WAVE_F = `#version 300 es
precision highp float;in vec2 uv;out vec4 o;uniform sampler2D waveT;uniform vec4 step_,hull[8],hit,wake[2];uniform vec2 at;
// step_: shift in points x, z, speed of the waves squared, how much stays | hull: from, to (metres from the middle) at the last and at this step, for both floats; wake: half width, depth, foam, load | hit: place, size, strength
vec2 cap(vec2 p,vec4 h,float w){vec2 b=h.zw-h.xy,a=p-h.xy;float k=clamp(dot(a,b)/max(dot(b,b),.01),0.,1.),d=length(a-b*k)/w;return vec2(max(0.,1.-d*d*.5),k);}
float dent(vec2 p,vec4 h,float w){float d=cap(p,h,w).x;return smoothstep(.0,1.,d);}
void main(){ivec2 i=ivec2(gl_FragCoord.xy)+ivec2(step_.xy),m=ivec2(511);vec4 q=vec4(0.);float L=0.;
 if(all(greaterThan(i,ivec2(0)))&&all(lessThan(i,m))){q=texelFetch(waveT,i,0);float a=texelFetch(waveT,i+ivec2(1,0),0).r+texelFetch(waveT,i-ivec2(1,0),0).r+texelFetch(waveT,i+ivec2(0,1),0).r+texelFetch(waveT,i-ivec2(0,1),0).r,b=texelFetch(waveT,i+ivec2(1),0).r+texelFetch(waveT,i-ivec2(1),0).r+texelFetch(waveT,i+ivec2(1,-1),0).r+texelFetch(waveT,i+ivec2(-1,1),0).r;L=(a*4.+b-20.*q.r)/6.;q.b=mix(q.b,.25*(texelFetch(waveT,i+ivec2(1,0),0).b+texelFetch(waveT,i-ivec2(1,0),0).b+texelFetch(waveT,i+ivec2(0,1),0).b+texelFetch(waveT,i-ivec2(0,1),0).b),.035);}
 vec2 p=(gl_FragCoord.xy-256.)*at.x;float v=(q.r-q.g)*step_.w,h=q.r+v+step_.z*L,g=h,foam=q.b*at.y;
 for(int k=0;k<2;k++){vec4 w=wake[k];if(w.x<=0.)continue;float was=dent(p,hull[k*2],w.x*2.),now=dent(p,hull[k*2+1],w.x*2.);h+=(was-now)*w.y;vec2 c=cap(p,hull[k*2+1],w.x*1.7);foam=max(foam,w.z*smoothstep(0.,.8,c.x)*smoothstep(.35,1.,c.y));}
 if(hit.w>0.){float r=length(p-hit.xy)/hit.z;h+=hit.w*(r*r-.9)*exp(-r*r*1.4);foam=max(foam,min(1.,hit.w*3.)*smoothstep(1.7,.6,r));}
 foam=max(foam,.55*smoothstep(.17,.55,abs(L)));vec2 e=abs(gl_FragCoord.xy/512.-.5);float edge=smoothstep(.5,.44,max(e.x,e.y));h=clamp(h*edge*.9985,-1.2,1.2);o=vec4(h,q.r*edge,min(foam,1.3)*edge,1.);}`;
// drops and sheets of spray: soft, torn at the rim, lit by the sun from behind
const SPRAY_F = HEAD + LIGHT + `in vec4 k;in vec3 v;in vec2 uv;out vec4 o;void main(){float r=dot(uv,uv);if(r>1.)discard;float t=texture(noiseT,uv*.17+k.rg*3.).g*.6+texture(noiseT,uv*.43+k.gb*5.).r*.4,a=k.a*smoothstep(1.,.15,r+.9*(t-.5))*smoothstep(.20,.62,t+.25);if(a<.004)discard;vec3 e=normalize(v);float glow=pow(max(0.,dot(e,sun.xyz)),12.);o=vec4(screen(fogged(vec3(.62)*(amb.rgb+sunC.rgb*(.42+1.3*glow)+lamps(v,vec3(0.,1.,0.))),v)),a);}`;
const RAW_V = HEAD + `layout(location=0) in vec3 a;layout(location=1) in vec4 c;layout(location=2) in vec2 t;out vec4 k;out vec3 v;out vec2 uv;void main(){v=a;k=c;uv=t;gl_Position=VP*vec4(a,1.);}`;
const RAW_F = HEAD + LIGHT + `in vec4 k;in vec3 v;in vec2 uv;out vec4 o;void main(){float r=dot(uv,uv);if(r>1.)discard;vec3 c=k.rgb*(amb.rgb+sunC.rgb*.5+lamps(v,vec3(0.,1.,0.)));o=vec4(screen(fogged(c,v)),k.a*(1.-r));}`;
/* the bolt itself: a thin white core in a soft blue glow */
const BOLT_F = HEAD + `in vec4 k;in vec3 v;in vec2 uv;out vec4 o;void main(){float x=abs(uv.x),d=length(v),h=v.y+eye.y,f=exp(-.25*fog.x*d*.5*(exp(-max(eye.y,0.)/fog.y)+exp(-max(h,0.)/fog.y)));o=vec4((vec3(.45,.60,1.)*.42*pow(1.-x,3.)+vec3(1.,1.,1.)*smoothstep(k.y*1.3,k.y*.6,x))*k.x*f,1.);}`;
/* rain and snow: every flake is worked out from its number, so nothing has to be sent for it. No two are alike: size, speed, shape, tumbling, and the gusts that carry whole clouds of them. Drawn last, on the finished picture */
const FLAKE_V = HEAD + `uniform vec3 R,U,off,rel,fell;uniform vec4 box,sky_;uniform float px;out vec2 uv;out vec3 v;out float k;flat out vec4 kind;   // box: side, size, 1 snow, length of the streak | sky_: strength of the gusts, amount, speed of the wind
vec3 h3(float n){vec3 p=fract(vec3(n)*vec3(.1031,.11369,.13787));p+=dot(p,p.yzx+19.19);return fract((p.xxy+p.yzz)*p.zyx);}
void main(){float N=float(gl_InstanceID)+1.;vec3 r=h3(N),r2=h3(N+7919.);float big=pow(r2.x,3.2),slow=mix(.55+.75*r2.y,.42+.85*sqrt(big)+.12*r2.y,1.-box.z);          // few large ones, many small ones. Large drops fall faster
 vec3 w0=mod(r*box.x+off+fell*vec3(1.,slow,1.),box.x)-box.x*.5,at=w0+eye.xyz;
 float t=eye.w;vec3 gust=vec3(sin(at.z*.071+t*.83)+.6*sin(at.x*.19-t*1.31),.55*sin(at.x*.11+at.z*.09+t*1.07),cos(at.x*.063-t*.71)+.6*sin(at.z*.21+t*1.57))*sky_.x;          // eddies: neighbours go the same way, others another way
 vec3 dance=box.z*(vec3(sin(t*(.7+1.6*r2.z)+r.x*40.),.35*sin(t*(1.2+r2.y)+r.y*50.),cos(t*(.6+1.5*r2.x)+r.z*45.))*(.10+.32*r2.y));vec3 p=w0+gust*mix(.25,.9,box.z)+dance;float d=length(p);
 float thick=.5+.5*sin(at.x*.043+t*.11)*sin(at.z*.037-t*.09)+.25*sin(at.x*.17-at.z*.13+t*.23);if(r2.z>clamp(sky_.y*(.35+1.1*thick),0.,1.)){gl_Position=vec4(0.,0.,2.,1.);uv=vec2(0.);v=vec3(0.);k=0.;kind=vec4(0.);return;}          // it falls in curtains, denser here and thinner there
 float s=box.y*mix(.40+2.1*big,.55+1.3*big,1.-box.z),w=max(s+mix(.0115,.011,box.z)*(1.-smoothstep(4.,32.,d)),mix(1.05,1.45,box.z)*d/px);vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;vec3 e=p/max(d,.01),go=rel;go.y=rel.y*slow;go+=gust*1.6;vec3 a=go*box.w*(.6+.8*r2.y);a-=e*dot(a,e);float l=length(a);
 float turn=(r.x*6.283+t*(r2.y-.5)*3.)*step(l,w*1.5);vec3 y=l>1e-4?a/l:U,x=normalize(cross(y,e));y=normalize(cross(e,x));vec2 g=vec2(cos(turn),sin(turn));vec3 X=x*g.x+y*g.y,Y=y*g.x-x*g.y;
 float tilt=mix(1.,.35+.65*abs(sin(t*(1.+2.*r2.x)+r.y*20.)),box.z*step(.004,s));uv=q;v=p+X*q.x*w*tilt+Y*q.y*(w+l*.5);k=pow(min(1.,s/w),.55)*(1.-smoothstep(box.x*.34,box.x*.5,d))*smoothstep(.35,.9,d)*pow(w/(w+l*mix(.16,.30,box.z)),.7);
 kind=vec4(floor(r2.y*4.),r.z*6.283,smoothstep(3.,9.,s/d*px),r2.x);gl_Position=VP*vec4(v,1.);}`;
const FLAKE_F = HEAD + `in vec2 uv;in vec3 v;in float k;flat in vec4 kind;out vec4 o;uniform vec4 box,lens,view_;uniform highp sampler2D depthT;uniform sampler2D noiseT;
vec3 screen(vec3 c){c*=cam.x;float L=max(c.r,max(c.g,c.b));if(L>.55)c*=(.55+(L-.55)/(1.+(L-.55)/1.9))/L;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return pow(clamp(c,0.,1.),vec3(1./2.2));}
vec3 lamps(vec3 v){vec3 c=vec3(0.);if(cam.w<.5)return c;for(int i=0;i<4;i++){if(lc[i].w<.5)continue;vec3 d=v-lp[i].xyz;float r=length(d);d/=r;float a=dot(d,ld[i].xyz);if(a<ld[i].w)continue;c+=lc[i].rgb*smoothstep(ld[i].w,mix(ld[i].w,1.,.85),a)/(r*r*.35+240.);}return c;}
void main(){float z=texture(depthT,gl_FragCoord.xy*view_.xy).r;if(z<=0.)discard;z=2.*lens.x*lens.y/(lens.y+lens.x-(2.*z-1.)*(lens.y-lens.x));float mine=1./gl_FragCoord.w,a=clamp((z-mine)*3.,0.,1.);if(a<=0.)discard;
 float r=length(uv),m;if(box.z>.5){float t=atan(uv.y,uv.x)+kind.y,soft_=1.-smoothstep(0.,1.,r);soft_*=soft_*1.25;
  if(kind.x<1.)m=1.-smoothstep(.55,.8,r+.28*(texture(noiseT,uv*.11+kind.w).r-.5)*2.);          // a torn clump of flakes
  else if(kind.x<2.){float s=abs(cos(t*3.));m=(1.-smoothstep(.0,.30,(1.-pow(s,6.))*r*1.6))*(1.-smoothstep(.85,1.,r))+.5*(1.-smoothstep(.2,.35,r))+.45*(1.-smoothstep(.03,.10,abs(r-.55)))*step(.75,s);}          // a star with six arms
  else if(kind.x<3.)m=1.-smoothstep(.45,.75,length(uv*vec2(1.,1.5+kind.w)));          // a small plate seen at a slant
  else m=1.-smoothstep(.35,.62,r);          // a round grain
  m=mix(soft_,m*(.7+.3*kind.w)*(1.-.5*r),kind.z*.28);}          // close flakes are out of focus, as in a photo: mostly a soft spot, with only a hint of their shape
 else{float q=1.-uv.y*uv.y;m=(exp(-3.6*uv.x*uv.x)-.0273)*q*sqrt(q);}          // a drop smeared by its own speed: soft at the sides, fading out at both ends, wider and paler when it is close and out of focus
 vec3 c=mix(vec3(.95,1.02,1.10),vec3(.92,.95,1.),box.z)*(amb.rgb*1.2+sunC.rgb*(.35+.35*pow(max(0.,dot(normalize(v),sun.xyz)),4.))+lamps(v)*3.);m*=k*a*mix(1.25,.95,box.z);m=min(m,1.);if(m<.004)discard;o=vec4(screen(c),m);}`;
/* instrument faces and screens: a picture that also shines by itself */
const FACE_V = HEAD + `layout(location=0) in vec3 a;layout(location=1) in vec2 t;layout(location=2) in vec3 n;uniform mat4 M;out vec2 uv;out vec3 v,m;void main(){v=(M*vec4(a,1.)).xyz;uv=t;m=mat3(M)*n;gl_Position=VP*vec4(v,1.);}`;
const FACE_F = HEAD + LIGHT + `in vec2 uv;in vec3 v,m;out vec4 o;uniform sampler2D card;uniform vec3 glow;uniform vec4 flat_;
void main(){vec4 t=flat_.a>0.?vec4(flat_.rgb,1.):texture(card,uv);if(t.a<.05)discard;vec3 c=pow(t.rgb/max(t.a,.01),vec3(2.2));vec3 s=lit(c,normalize(m),v,v+eye.xyz,0.,.7)+c*glow;o=vec4(screen(s),t.a);}`;
root.X1Shaders = {JOIN_F, SPEED_F, TREED_F, FLAKE_V, FLAKE_F, T_V, T_F, M_V, M_F, DEPTH_F, TREE_V, TREE_F, PLACE_V, PLACE_F, LEAF_V, LEAF_F, BLADE_V, BLADE_F, SKY_V, SKY_F, WIDE_V, CLOUD_F, COVER_F, GLOW_F, LAST_F, DOT_V, DOT_F, RAW_V, RAW_F, WAVE_F, SPRAY_F, BOLT_F, FACE_V, FACE_F};
})(window);
