Shader "TenFe/Pilgrim"
{
 Properties { _MainTex ("UV",2D)="white" {} _FiberTex ("Fibers",2D)="white" {} _Skin ("Skin",Color)=(1,1,1,1) _Cloth ("Cloth",Color)=(.2,.3,.3,1) }
 SubShader {
 Tags { "RenderType"="Opaque" }
 Cull Off
 CGPROGRAM
 #pragma surface surf Standard fullforwardshadows addshadow
 #pragma target 3.0
 struct Input { float4 color:COLOR; float2 uv_MainTex; float2 uv2_FiberTex; };
 fixed4 _Skin, _Cloth;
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
 void surf(Input IN,inout SurfaceOutputStandard o){
   o.Albedo=IN.color.a<.5 ? IN.color.rgb : dress(IN.uv_MainTex,IN.color.rgb);
   o.Smoothness=IN.color.a<.5 ? .4 : .22;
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
