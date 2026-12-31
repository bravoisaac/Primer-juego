using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;

namespace TenFe
{
    [Serializable]
    public sealed class Appearance
    {
        public int version=1;
        // Zero keeps profiles created before the studio bases in their original outfit.
        public int body;
        public string name="Peregrino";
        public int[] values={50,50,50,50,50,50,50,50,50,50,50,50,1,0,1,1,2,0,0};
        public static int Max(int i) => i<12 ? 100 : i==12 ? 3 : i==13 || i==18 ? 1 : i==15 || i==16 ? 6 : 5;
        public bool Valid()
        {
            if(version!=1 || body<0 || body>7 || name==null || name.Length>20 || values==null || values.Length!=19) return false;
            for(int i=0;i<19;i++) if(values[i]<0 || values[i]>Max(i)) return false;
            return true;
        }
        public Appearance Copy() => new Appearance {name=name,body=body,values=(int[])values.Clone()};
        internal static Appearance Base(int type,string title)
        {
            var look=new Appearance {body=type,name=title};
            if(type!=0)look.values=new[]{type==2?38:63,50,50,50,46,50,50,50,50,50,50,50,0,0,1,0,3,0,0};
            if(type==3)look.values=new[]{67,44,43,56,40,47,67,38,59,54,50,50,1,0,1,0,0,2,0};
            if(type==4)look.values=new[]{31,54,35,63,36,45,42,30,66,41,46,50,3,0,0,4,4,3,0};
            if(type==5)look.values=new[]{62,46,41,54,37,43,72,37,58,55,53,50,1,0,2,0,2,0,0};
            if(type==6)look.values=new[]{31,57,35,51,34,43,39,31,64,41,50,50,3,0,0,6,6,3,0};
            if(type==7)look.values=new[]{50,50,50,50,50,50,50,50,50,50,50,50,2,0,1,0,3,5,0};
            return look;
        }
        static readonly int[][] Forms={
            new[]{66,46,58,46,38,50,75,44,54,68,47,76},
            new[]{37,54,37,54,61,48,31,29,75,28,51,44},
            new[]{36,48,33,48,59,60,45,42,61,34,57,30}
        };
        internal void MixFrom(Appearance start,int form,int face,int body)
        {
            for(int i=0;i<12;i++)
            {
                int weight=i<6 ? face : body;
                values[i]=(start.values[i]*(100-weight)+Forms[form][i]*weight+50)/100;
            }
        }
    }

    // Immutable rest coordinates and sparse shape displacements from rostros.py.
    internal sealed class PilgrimModel : IDisposable
    {
        readonly Vector3[] rest, points;
        readonly Vector3[][] studies = new Vector3[2][];
        int activeBase;
        Matrix4x4[] bind;
        readonly Color[] colors;
        readonly byte[] zones, parts, visibility;
        readonly int[] triangles;
        readonly List<int> visible=new List<int>();
        readonly (int id,Vector3 offset)[][] morphs;
        public readonly Mesh mesh=new Mesh {name="Peregrino"};
        public readonly Material material;
        static readonly string[][] palette={
            new[]{"f1c8a6","d99e79","b57b55","955c3c","6d412f","492c24"},
            new[]{"221b1b","51352c","89452d","bb925c","b6b4b1","554d62","8d4439"},
            new[]{"729da8","789466","c68c37","59402c","a391be","e3d8b7","25c9bd"},
            new[]{"235958","773831","34465e","635070","747066","302c32"}};
        static Color Tint(string hex)
        {
            ColorUtility.TryParseHtmlString("#"+hex,out var color);
            return color;
        }
        static Vector3 ReadPoint(BinaryReader r)=>new Vector3(-r.ReadInt16(),r.ReadInt16(),r.ReadInt16())*.0001f;
        public PilgrimModel()
        {
            material=new Material(Resources.Load<Shader>("TenFe/PilgrimSurface"));
            using var r=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>("TenFe/Pilgrim").bytes));
            int n=r.ReadInt32(),m=r.ReadInt32(),k=r.ReadInt32();
            rest=new Vector3[n]; points=new Vector3[n]; colors=new Color[n];
            var uv=new Vector2[n];
            for(int i=0;i<n;i++){rest[i]=ReadPoint(r);uv[i]=rest[i];}
            zones=r.ReadBytes(n);parts=r.ReadBytes(n);
            triangles=new int[m];
            for(int i=0;i<m;i++) triangles[i]=r.ReadUInt16();
            morphs=new (int,Vector3)[k][];
            for(int i=0;i<k;i++)
            {
                var changes=morphs[i]=new (int,Vector3)[r.ReadInt32()];
                for(int j=0;j<changes.Length;j++)changes[j]=(r.ReadUInt16(),ReadPoint(r));
            }
            visibility=r.ReadBytes(n*4);
            var fibers=new Vector2[n];
            for(int i=0;i<n;i++) fibers[i]=new Vector2(r.ReadByte()/255f,r.ReadByte()/255f);
            mesh.vertices=rest;mesh.uv=uv;mesh.uv2=fibers;
            baseUv=uv;baseFiber=fibers;
            for(int j=0;j<studies.Length;j++)
            {
                studies[j]=new Vector3[n];
                for(int i=0;i<n;i++)studies[j][i]=ReadPoint(r);
            }
            // Structured third coordinate for the front/back neckline and hair boundary.
            mesh.uv3=Array.ConvertAll(rest,p=>new Vector2(p.z,0));
        }
        readonly Vector2[] baseUv,baseFiber;
        Vector3[] heroRest,heroPoints;
        Vector2[] heroUv;
        bool[] heroArm;
        int[] heroIndices;
        Texture2D heroMap;
        (int id,Vector3 delta)[][] heroMorphs;
        void LoadHero()
        {
            if(heroRest!=null)return;
            using var r=new BinaryReader(new MemoryStream(Resources.Load<TextAsset>("TenFe/UmbriaV03").bytes));
            int n=r.ReadInt32(),m=r.ReadInt32();
            heroRest=new Vector3[n];heroPoints=new Vector3[n];heroUv=new Vector2[n];heroArm=new bool[n];
            for(int i=0;i<n;i++){
                heroRest[i]=new Vector3(-r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
                heroUv[i]=new Vector2(r.ReadSingle(),r.ReadSingle());
                heroArm[i]=r.ReadSingle()==5f;
            }
            heroIndices=new int[m];
            for(int i=0;i<m;i+=3){
                heroIndices[i]=r.ReadUInt16();heroIndices[i+2]=r.ReadUInt16();heroIndices[i+1]=r.ReadUInt16();
            }
            heroMorphs=new (int,Vector3)[12][];
            for(int i=0;i<12;i++){
                var key=new (int,Vector3)[r.ReadInt32()];
                for(int j=0;j<key.Length;j++)key[j]=(r.ReadUInt16(),ReadPoint(r));
                heroMorphs[i]=key;
            }
            heroMap=new Texture2D(2,2,TextureFormat.RGBA32,true);
            if(!ImageConversion.LoadImage(heroMap,r.ReadBytes((int)(r.BaseStream.Length-r.BaseStream.Position)),true))
                throw new InvalidDataException("Atlas Umbria");
            heroMap.wrapMode=TextureWrapMode.Clamp;
        }
        void SetHero(int[] settings)
        {
            LoadHero();
            bool switching=activeBase!=7;
            activeBase=7;
            Array.Copy(heroRest,heroPoints,heroRest.Length);
            for(int i=0;i<12;i++)
                foreach(var change in heroMorphs[i])heroPoints[change.id]+=change.delta*((settings[i]-50)*.02f);
            if(switching)mesh.Clear();
            mesh.vertices=heroPoints;
            if(switching){
                mesh.uv=heroUv;mesh.triangles=heroIndices;
                material.SetFloat("_Study",7);
                material.SetTexture("_MainTex",heroMap);
                if(bind!=null){UpdateArmPose();SetWeights(heroRest);}
            }
            mesh.RecalculateNormals();mesh.RecalculateBounds();
        }
        public void Set(Appearance look)
        {
            var a=look.values;
            if(look.body==7){SetHero(a);return;}
            bool restore=activeBase==7;
            if(restore){
                mesh.Clear();mesh.vertices=rest;mesh.uv=baseUv;mesh.uv2=baseFiber;
                mesh.uv3=Array.ConvertAll(rest,p=>new Vector2(p.z,0));
                material.SetTexture("_MainTex",Texture2D.whiteTexture);
            }
            Array.Copy(rest,points,rest.Length);
            activeBase=look.body;
            if(activeBase>0)
                for(int i=0;i<points.Length;i++)points[i]+=studies[(activeBase-1)%2][i];
            if(bind!=null) UpdateArmPose();
            for(int i=0;i<morphs.Length;i++)
            {
                float amount=(a[i]-50)*.02f;
                foreach(var change in morphs[i])points[change.id]+=amount*change.offset;
            }
            if(activeBase>=3)
            {
                float Square(float v)=>v*v;
                for(int i=0;i<points.Length;i++)
                {
                    Vector3 r=rest[i]*100;
                    if(activeBase>=5)
                    {
                        float cuff=Mathf.Exp(-Square((r.y+.48f*Mathf.Abs(Mathf.Abs(r.x)-12)-37)/3));
                        points[i].x+=Mathf.Sign(r.x)*(Mathf.Abs(r.x)-12)*.0014f*cuff;
                        points[i].z*=1+.16f*cuff+.13f*Mathf.Exp(-Square((r.y-152)/3));
                    }
                    if(r.y<151)continue;
                    float h=Mathf.Clamp01((r.y-151)/11);
                    float eye=Mathf.Exp(-Square((Mathf.Abs(r.x)-3.45f)/2.8f)-Square((r.y-174.2f)/2.1f))*Mathf.Clamp01(r.z/5);
                    float jaw=Mathf.Exp(-Square((r.y-165)/4.7f));
                    float nose=Mathf.Exp(-Square(r.x/1.8f)-Square((r.y-169.6f)/2.6f));
                    points[i].x+=eye*(r.x-Mathf.Sign(r.x)*3.32f)*.0027f;
                    points[i].x*=1+h*(.147f-jaw*(activeBase%2==1?.137f:.128f));
                    points[i].y+=(points[i].y-(activeBase%2==1?1.685f:1.577f))*h*.082f+eye*(r.y-173.84f)*.010f;
                    points[i].z=points[i].z*(1+.09f*h)-nose*.013f*Mathf.Clamp01(r.z/6);
                    if(activeBase>=5){
                        float front=Mathf.Clamp01(r.z/5);
                        points[i].x*=1-h*(activeBase==6?.075f:.04f)-jaw*.034f;
                        points[i].y-=eye*(r.y-173.84f)*.0058f;
                        points[i].z+=front*(nose*.009f-eye*.0035f);
                        if(parts[i]==3||parts[i]==8){
                            points[i].x+=Mathf.Sign(r.x)*(.005f*Mathf.Sin(r.y*.61f+r.z*.24f)+.003f*Mathf.Sin(r.y*.84f-r.x))*(1-Mathf.Clamp01((r.y-165)/15));
                            points[i].y-=.013f*Mathf.Exp(-Square(r.x/3))*front;
                            points[i].x+=Mathf.Sign(r.x)*.009f*front*Mathf.Exp(-Square((r.y-180)/2.6f))*Mathf.Clamp01(Mathf.Abs(r.x)/2);
                        }
                    }
                }
            }
            var shades=new[]{palette[0][a[14]],palette[1][a[15]],"bfae9f",palette[2][a[16]],"21191a","ac605b",
                palette[3][a[17]],"493329","cb994b","302f32","f7c46b","ffffff"};
            var tints=Array.ConvertAll(shades,Tint);
            material.SetColor("_Skin",tints[0]);material.SetColor("_Cloth",tints[6]);
            material.SetFloat("_Study",activeBase);
            material.SetFloat("_Cropped",a[12]==0?1:0);
            material.SetFloat("_TintStrength",a[17]==0?0:.56f);
            material.SetColor("_Hair",tints[1]);
            if(QualitySettings.activeColorSpace==ColorSpace.Linear)
                for(int i=0;i<tints.Length;i++)tints[i]=tints[i].linear;
            // High bit identifies separately modelled details, including the collar and hair.
            for(int i=0;i<colors.Length;i++)
            {
                colors[i]=tints[zones[i]&127];
                float ao=visibility[4*i+a[12]]/255f;
                colors[i]*=Mathf.Lerp(.38f,1,ao);
                colors[i].a=(zones[i]&128)!=0 ? (zones[i]&127)/32f : 1;
            }
            visible.Clear();
            for(int i=0;i<triangles.Length;i+=3)
            {
                int part=parts[triangles[i]];
                if(activeBase>=5 && part==7 && rest[triangles[i]].y<.1f)continue;
                if(part>=8){if(activeBase<5 || a[12]!=(part==8?3:1))continue;}
                else if(part!=0 && (part==6?activeBase!=0:part==7?activeBase==0:part==4?a[13]==0:part==5?a[18]==0:a[12]!=part))continue;
                // Mirroring X for the Unity camera reverses winding.
                visible.Add(triangles[i]);visible.Add(triangles[i+2]);visible.Add(triangles[i+1]);
            }
            mesh.vertices=points;mesh.colors=colors;mesh.SetTriangles(visible,0);mesh.RecalculateNormals();
            if(restore && bind!=null)SetWeights(rest);
        }

        void UpdateArmPose()
        {
            for(int i=3;i<=4;i++)
            {
                int side=i==3?-1:1;
                var pivot=new Vector3(side*.215f,1.425f,0);
                bind[i]=Matrix4x4.Rotate(Quaternion.Euler(0,0,side*(activeBase==0?-16:2)))*Matrix4x4.Translate(-pivot);
            }
            mesh.bindposes=bind;
        }
        // Reuse the existing five driven joints, leaving controller dimensions and hit tests unchanged.
        public void Equip(ActorVisual actor)
        {
            var node=new GameObject("Peregrino personalizado");
            node.transform.SetParent(actor.body,false);
            var skin=node.AddComponent<SkinnedMeshRenderer>();
            var bones=new[]{actor.body,actor.leftLeg,actor.rightLeg,actor.shieldArm,actor.swordArm};
            bind=new Matrix4x4[5];

            for(int i=0;i<5;i++)
            {
                int sign=i%2==1?-1:1;
                Vector3 pivot=i==0?Vector3.up:i<3?new Vector3(sign*.095f,.92f,0):new Vector3(sign*.215f,1.425f,0);
                if(i!=0)bones[i].localPosition=pivot-Vector3.up;
                bind[i]=Matrix4x4.Rotate(Quaternion.Euler(0,0,i>=3?-sign*16:0))*Matrix4x4.Translate(-pivot);
            }
            SetWeights(activeBase==7?heroRest:rest);
            BindVisual(actor,skin,bones);
        }
        void SetWeights(Vector3[] source)
        {
            var weights=new BoneWeight[source.Length];
            for(int i=0;i<source.Length;i++)
            {
                var p=source[i];float x=Mathf.Abs(p.x);
                // The anatomical mesh tags the complete arm, including the fingertips.
                bool arm=activeBase==7 ? heroArm[i] : x>.203f && p.y>.72f && p.y<1.53f;
                float w=arm?Mathf.SmoothStep(0,1,Mathf.InverseLerp(activeBase==7?.158f:.196f,activeBase==7?.224f:.275f,x)):
                    Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.03f,.805f,p.y));
                if(activeBase==7 && arm){
                    float shoulder=Mathf.SmoothStep(0,1,(p.y-1.35f)/.08f);
                    w=1-.43f*shoulder;
                }
                weights[i]=new BoneWeight{boneIndex0=(arm?3:1)+(p.x>0?1:0),weight0=w,boneIndex1=0,weight1=1-w};
            }
            mesh.boneWeights=weights;
        }
        void BindVisual(ActorVisual actor,SkinnedMeshRenderer skin,Transform[] bones)
        {
            foreach(var r in actor.body.GetComponentsInChildren<MeshRenderer>())
            {
                var t=r.transform;
                if(t.parent==actor.swordArm && t.name!="Placa")
                    t.localPosition+=new Vector3(.23f,-.11f,0);
                else if(t.parent==actor.shieldArm && t.name!="Placa")
                    t.localPosition+=new Vector3(-.2f,-.18f,0);
                else r.enabled=false;
            }
            UpdateArmPose();
            skin.sharedMesh=mesh;skin.bones=bones;skin.rootBone=actor.body;skin.sharedMaterial=material;
            skin.localBounds=new Bounds(Vector3.zero,Vector3.one*3);
        }
        public void Dispose(){if(heroMap!=null)UnityEngine.Object.Destroy(heroMap);UnityEngine.Object.Destroy(mesh);UnityEngine.Object.Destroy(material);}
    }
}
