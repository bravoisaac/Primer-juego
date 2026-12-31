Shader "TenFe/Pilgrim"
{
 Properties { _Study ("Base", Float)=0 _Cropped ("Short", Float)=0 _TintStrength ("Tint", Float)=0 _Hair ("Hair",Color)=(0,0,0,1) _MainTex ("UV",2D)="white" {} _FiberTex ("Fibers",2D)="white" {} _Skin ("Skin",Color)=(1,1,1,1) _Cloth ("Cloth",Color)=(.2,.3,.3,1) }
 SubShader {
 Tags { "RenderType"="Opaque" }
 Cull Off
 CGPROGRAM
 #pragma surface surf Standard fullforwardshadows addshadow vertex:vert
 #pragma target 3.0
 struct Input { float3 worldNormal; float restDepth; float4 color:COLOR; float2 uv_MainTex; float2 uv2_FiberTex; };
 fixed4 _Skin, _Cloth, _Hair;
 float _Study,_Cropped,_TintStrength;
 void vert(inout appdata_full v,out Input o){
   UNITY_INITIALIZE_OUTPUT(Input,o);
   o.restDepth=v.texcoord2.x;
 }
float3 uniformColor(float3 p,float3 dye,float3 baseColor,bool sun){
 float x=abs(p.x),y=p.y;
 float3 gold=float3(.99,.73,.35),dark=float3(.125,.109,.165),ivory=float3(.96,.89,.75);
 #ifndef UNITY_COLORSPACE_GAMMA
 gold=GammaToLinearSpace(gold);
 dark=GammaToLinearSpace(dark);
 ivory=GammaToLinearSpace(ivory);
 #endif
 if(y>155.)return baseColor;
 float boot=y+.48*abs(x-12.);
 if(boot<40.)return abs(boot-38.)<.87||abs(boot-34.)<.4||abs(y-8.)<.6?gold:dark*(1.4+.18*cos(y*.76));
 if(x>30.&&y<122.){
   float hand=y-.57*(x-38.);
   if(hand<90.)return baseColor;
   if(hand<114.)return abs(hand-112.)<1.4||abs(hand-93.)<.8||abs(hand-101.-3.*sin(p.z*.51))<.46?gold:dark*1.48;
   return dye;
 }
 if(y<87.)return dark;
 float belt=y+(sun?-.16:.17)*p.x;
 if(belt<106.&&belt>99.)return abs(belt-102.5)>2.65||x+abs(belt-102.5)<2.8?gold:dark;
 if(y<101.)return abs(y-90.-.34*x)<.66?gold:dye*.8;
 float neck=y-(sun?.55*x:.39*x);
 float r=length(float2(x,y-131.));
 if(p.z>0.&&r<5.2){
   if(sun)return r<1.85||abs(r-3.8)<.53?gold:dark;
   return length(float2(p.x+1.4,y-132.))>3.45&&r<4.6?ivory:dark;
 }
 if(abs(neck-134.)<.83||abs(neck-131.)<.32||abs(y-153.)<.63)return gold;
 if(neck>134.)return sun?float3(.58,.16,.12):ivory;
 if(abs(x-1.8)<.34||abs(x-.46*(y-106.))<.34)return gold;
 return dye*(.89+.11*cos(.5*x));
}
 float3 studio(float2 uv,float depth){
   float x=abs(uv.x)*100,y=uv.y*100,z=depth*100;
   if(_Cropped>.5 && y>lerp(166.7,179.25,smoothstep(-4,7.85,z)))return _Hair.rgb;
   float neck=lerp(148.5,143.8,smoothstep(-3,6,z))+.047*x*x;
   float strap=min(21.4,16.4+.078*pow(max(0,144-y),1.78));
   if(y>neck || (y>120 && x>strap) || x>26 || y<76.3+.055*x)return _Skin.rgb;
   float3 gray=float3(.236,.222,.218),gold=float3(.99,.74,.37);
   #ifndef UNITY_COLORSPACE_GAMMA
   gray=GammaToLinearSpace(gray);
   gold=GammaToLinearSpace(gold);
   #endif
   if(_Study>2.5){
     if(abs(y-102)<.55 || abs(y-77.8-.055*x)<.32)return gold;
     return _Cloth.rgb*(y<102?.49:1.1);
   }
   return lerp(gray,_Cloth.rgb,_TintStrength)*(y<102?.84:1);
 }
 float3 dress(float2 xy,float3 base) {
   float x=abs(xy.x)*100,y=xy.y*100;
   float3 gold=GammaToLinearSpace(float3(.81,.59,.29)), leather=GammaToLinearSpace(float3(.255,.16,.115));
   #ifdef UNITY_COLORSPACE_GAMMA
   gold=float3(.81,.59,.29); leather=float3(.255,.16,.115);
   #endif
   if(y>156) return base;
   if(y>152+min(x*.45,5)) return _Skin.rgb;
   float edge=y-137-x*.53;
   if(y>117 && x<24) {
     if(abs(edge)<.58 || abs(edge+2)<.17) return gold;
     if(edge>0) return _Cloth.rgb*.56;
     if(abs(length(float2(x,y-130))-4)<.38 || (abs(x-.36*abs(y-130))<.36 && abs(y-130)<6)) return gold;
   }
   float u=y-(x-38)*.59;
   if(x>31 && u<115){
     if(u<89)return _Skin.rgb;
     return (u<90.5||u>113.5||abs(u-92)<.34||abs(u-111.8)<.36)?gold:leather*(.73+.19*cos(u*1.1));
   }
   if(y<38){
     float h=y+abs(x-12)*.51;
     return (abs(h-36)<.92||abs(h-33.8)<.35||abs(y-8)<.41)?gold:leather;
   }
   if(y<91)return base;
   if(y<93||abs(y-103)<.65||abs(y-109)<.65)return gold;
   if(y>103&&y<109){
     if(x<3.5)return x>2.6||abs(y-106)>2.05||x+abs(y-106)<1.72?gold:_Cloth.rgb*.48;
     return leather;
   }
   if(x>23&&y>123){
      float band=y-.59*(x-26);
      if(band>127)return abs(band-128)<.75||abs(band-130)<.32?gold:_Cloth.rgb*.48;
   }
   if(y<127&&abs(y-113-x*.92)<.42)return gold*.82;
   if(y<109&&abs(y-97-1.3*cos(x*.48))<.44)return gold;
   float seam=min(x,abs(x-1.55));
   float aa=clamp(fwidth(x)*.52,.035,.32);
   return lerp(gold,_Cloth.rgb*(.86+.14*cos(.37*x)),smoothstep(.32-aa,.32+aa,seam));
 }
 sampler2D _MainTex;
 void surf(Input IN,inout SurfaceOutputStandard o){
   if(_Study>6.5){
     float3 pigment=tex2D(_MainTex,IN.uv_MainTex).rgb;
     o.Albedo=pigment*.73;
     o.Emission=pigment*.27;
     o.Smoothness=.19;
     return;
   }
   o.Albedo=IN.color.a<.5 ? IN.color.rgb : (_Study>.5 ? studio(IN.uv_MainTex,IN.restDepth) : dress(IN.uv_MainTex,IN.color.rgb));
   o.Smoothness=IN.color.a<.5 ? .4 : .22;
   if(_Study>2.5){
     if(_Study>4.5 && (IN.color.a>.5 || IN.uv_MainTex.y<.1))
       o.Albedo=uniformColor(float3(-IN.uv_MainTex.x,IN.uv_MainTex.y,IN.restDepth)*100,_Cloth.rgb,o.Albedo,_Study<5.5);
     if(IN.color.a>.5 && IN.uv_MainTex.y>1.51 && IN.restDepth>.03){
       float2 q=abs(IN.uv_MainTex)*100;
       float socket=length((q-float2(3.38,174.05))/float2(2.36,1.37));
       o.Albedo*=lerp(float3(.59,.47,.49),float3(1,1,1),smoothstep(.26,1.48,socket));
       float2 bridge=(q-float2(1.05,171.5))*float2(1.55,.58);
       o.Albedo*=1-.12*exp(-dot(bridge,bridge));
     }
     float k=dot(normalize(IN.worldNormal),normalize(float3(-.52,.8,.65)));
     o.Emission=o.Albedo*(float3(.33,.28,.35)+.25*smoothstep(.04,.09,k)+.12*smoothstep(.58,.63,k));
     o.Albedo*=.35;
   }
   float zone=IN.color.a*32;
   if(abs(zone-1)<.4 && IN.uv2_FiberTex.y>.001){
     float u=IN.uv2_FiberTex.x;
     float t=IN.uv2_FiberTex.y;
     float line=u+.013*sin(t*13+u*11);
     float fade=1-smoothstep(.003,.015,fwidth(line));
     o.Albedo*=.76+.22*smoothstep(0,.5,t)+fade*(.09*sin(line*241)+.065*sin(line*522));
     o.Smoothness=.48;
   }
   if(abs(zone-8)<.4 || abs(zone-10)<.4){o.Metallic=.68;o.Smoothness=.72;}
   if(abs(zone-3)<.4 || abs(zone-11)<.4){o.Smoothness=.84;o.Emission=o.Albedo*.18;}
 }
 ENDCG
 }
 Fallback "Standard"
}
