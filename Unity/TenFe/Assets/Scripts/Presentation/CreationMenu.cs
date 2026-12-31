using System;
using System.IO;
using UnityEngine;

namespace TenFe
{
    internal sealed class CreationMenu : IDisposable
    {
        static readonly string[] names={"Mandíbula","Pómulos","Nariz","Separación de ojos","Altura de cejas","Ancho de boca",
            "Hombros","Cintura","Piernas","Corpulencia","Cabeza","Estatura","Peinado","Barba","Piel","Cabello","Iris","Túnica","Marcas de oro"};
        static readonly string[] tabs={"Rostro","Cuerpo","Estilo","Mezcla"};
        static readonly string[] forms={"Vigía del alba","Heraldo de ceniza","Oráculo del ocaso"};
        static readonly string[] lights={"Estudio","Ocaso","Día"};
        static readonly string[] bases={"Fantasía","Masculino","Femenino","Anime · Hombre","Anime · Mujer","Aren · Sol","Nara · Luna","Umbría"};
        Appearance mixBase;
        int form,faceMix,bodyMix,lighting;
        Light keyLight;
        readonly GameSession game;
        PilgrimModel live, preview;
        Appearance draft;
        Camera camera;
        RenderTexture image;
        int tab;
        float yaw;
        bool closeUp=true,dirty;
        string note;
        public bool Open => draft!=null;
        public CreationMenu(GameSession session)
        {
            game=session;
            var saved=game.Progress.appearance;
            if(saved!=null && saved.Valid()) Apply(saved);
            else if(saved==null) Apply(Appearance.Base(7,"Umbría"));
        }
        void Apply(Appearance a)
        {
            if(live==null)
            {
                live=new PilgrimModel();
                live.Set(a);
                live.Equip(game.Player.visual);
            }
            else live.Set(a);
        }
        public void Begin()
        {
            draft=game.Progress.appearance?.Copy() ?? Appearance.Base(7,"Umbría");
            closeUp=draft.body==0;tab=closeUp?0:1;yaw=0;
            note="Solo cambia la apariencia";
            if(preview==null)
            {
                preview=new PilgrimModel();
                var root=new GameObject("Vista de apariencia");
                root.transform.position=Vector3.up*1000;
                camera=root.AddComponent<Camera>();
                camera.enabled=false;camera.orthographic=true;camera.farClipPlane=8;
                camera.clearFlags=CameraClearFlags.SolidColor;
                camera.backgroundColor=new Color(.105f,.135f,.145f);
                camera.cullingMask=1<<30;
                image=new RenderTexture(768,768,24);
                camera.targetTexture=image;
                var model=new GameObject("Estudio"){layer=30};
                model.transform.position=Vector3.up*1000;
                model.transform.SetParent(root.transform,true);
                model.AddComponent<MeshFilter>().sharedMesh=preview.mesh;
                model.AddComponent<MeshRenderer>().sharedMaterial=preview.material;
                model.transform.SetParent(null,true);
                subject=model;
                var lamp=new GameObject("Luz de retrato");
                lamp.transform.SetParent(root.transform,false);
                keyLight=lamp.AddComponent<Light>();
                keyLight.type=LightType.Point;keyLight.range=6;
                keyLight.cullingMask=1<<30;
            }
            subject.SetActive(true);
            camera.gameObject.SetActive(true);
            ResetMix();Refresh();
        }
        void ResetMix(){mixBase=draft.Copy();faceMix=bodyMix=0;}
        int Weight(HudTheme theme,float x,float y,string label,int value)
        {
            theme.Text(new Rect(x,y,270,26),label,theme.Body);
            theme.Text(new Rect(x+330,y,112,26),value+" %",theme.Right);
            return Mathf.RoundToInt(GUI.HorizontalSlider(new Rect(x,y+39,440,18),value,0,100,theme.Slider,theme.Thumb));
        }
        GameObject subject;
        void Refresh(){if(draft.body==7 && tab>1)tab=0;preview.Set(draft);dirty=true;}
        void Render()
        {
            float height=closeUp?1.742f:.95f;
            if(draft.body==7)height=closeUp?1.58f:.86f;
            else if(draft.body!=0)height=(closeUp?1.67f:.914f)*(draft.body%2==0?.936f:1f);
            camera.backgroundColor=draft.body!=0?new Color(.43f,.42f,.41f):new Color(.105f,.135f,.145f);
            camera.transform.position=new Vector3(0,1000+height*(1+(draft.values[11]-50)*.00094f),2.4f);
            camera.transform.rotation=Quaternion.Euler(0,180,0);
            camera.orthographicSize=closeUp?.26f:1.12f;
            keyLight.color=lighting==1 ? new Color(1,.6f,.32f) : lighting==2 ? new Color(.85f,.94f,1) : Color.white;
            keyLight.intensity=lighting==2 ? 2.6f : 2.1f;
            keyLight.transform.localPosition=lighting==1 ? new Vector3(.94f,.36f,.6f) :
                lighting==2 ? new Vector3(.1f,.75f,.36f) : new Vector3(-.68f,.64f,.46f);
            subject.transform.rotation=Quaternion.Euler(0,yaw,0);
            bool fog=RenderSettings.fog;
            try {RenderSettings.fog=false;camera.Render();dirty=false;}
            finally {RenderSettings.fog=fog;}
        }
        public void Cancel()
        {
            draft=null;
            subject.SetActive(false);
            camera.gameObject.SetActive(false);
        }
        void Import()
        {
            string path=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),"Downloads","TenFe-personaje.json");
            try
            {
                if(!File.Exists(path)){note="Busca TenFe-personaje.json en Descargas";return;}
                if(new FileInfo(path).Length>4096)throw new InvalidDataException();
                var result=JsonUtility.FromJson<Appearance>(File.ReadAllText(path));
                if(result==null || !result.Valid())throw new InvalidDataException();
                draft=result;ResetMix();Refresh();note="Importado. Confirma para guardar.";
            }
            catch(Exception e) when(e is IOException || e is InvalidDataException || e is UnauthorizedAccessException || e is ArgumentException)
            {note="No se pudo leer el personaje";}
        }
        public void Draw(HudTheme t,float w,float h)
        {
            float x=w/2-570,y=h/2-330;
            t.Box(new Rect(0,0,w,h),new Color(.03f,.04f,.05f));
            t.Text(new Rect(x,y,540,44),"FORJA DEL PEREGRINO",t.Section);
            draft.name=GUI.TextField(new Rect(x,y+52,305,36),draft.name,20);
            if(GUI.Button(new Rect(x+320,y+52,160,36),"Importar",t.Button))Import();
            for(int i=0;i<(draft.body==7?2:tabs.Length);i++)
                if(GUI.Button(new Rect(x+i*122,y+103,116,39),tabs[i],i==tab?t.PrimaryButton:t.Button))
                {tab=i;closeUp=i!=1;dirty=true;ResetMix();}
            if(tab==3)
            {
                for(int i=0;i<forms.Length;i++)
                    if(GUI.Button(new Rect(x,y+162+i*48,460,40),forms[i],i==form?t.PrimaryButton:t.Button))
                    {form=i;ResetMix();}
                int f=Weight(t,x,y+332,"Mezcla de rostro",faceMix);
                int b=Weight(t,x,y+418,"Mezcla de cuerpo",bodyMix);
                if(f!=faceMix || b!=bodyMix)
                {
                    closeUp=f!=faceMix;
                    faceMix=f;bodyMix=b;
                    draft.MixFrom(mixBase,form,f,b);
                    Refresh();
                }
            }
            else for(int i=tab*6;i<(tab==2?19:tab*6+6);i++)
            {
                float row=y+164+(i-tab*6)*50;
                t.Text(new Rect(x,row,175,28),i==17&&draft.body!=0?"Ropa":names[i],t.Body);
                int a=draft.values[i];
                int next=Mathf.RoundToInt(GUI.HorizontalSlider(new Rect(x+180,row+10,235,20),a,0,Appearance.Max(i),t.Slider,t.Thumb));
                if(next!=a){draft.values[i]=next;Refresh();}
                t.Text(new Rect(x+420,row,60,28),i<12?next.ToString():(next+1).ToString(),t.Right);
            }
            if(GUI.Button(new Rect(x,y+528,232,40),"Al azar",t.Button))
            {
                var rng=new System.Random();
                for(int i=0;i<19;i++)draft.values[i]=rng.Next(Appearance.Max(i)+1);
                ResetMix();Refresh();
            }
            if(GUI.Button(new Rect(x+246,y+528,234,40),"Restablecer",t.Button)){draft=Appearance.Base(draft.body,draft.name);ResetMix();Refresh();}
            t.Text(new Rect(x,y+573,500,30),note,t.SmallGold);
            if(GUI.Button(new Rect(x,y+610,232,46),"Cancelar",t.Button)){Cancel();return;}
            if(GUI.Button(new Rect(x+246,y+610,234,46),"Confirmar",t.PrimaryButton))
            {
                if(game.SaveBlocked){note="Guardado bloqueado por partida incompatible";return;}
                var old=game.Progress.appearance;
                game.Progress.appearance=draft;
                if(!game.TestMode && !SaveStore.Write(game.Progress))
                {game.Progress.appearance=old;note="No se pudo guardar";return;}
                Apply(draft);Cancel();return;
            }
            Rect area=new Rect(x+540,y,600,600);
            var e=Event.current;
            if(e.type==EventType.MouseDrag && area.Contains(e.mousePosition))
            {yaw+=e.delta.x*.6f;dirty=true;e.Use();}
            if(dirty && e.type==EventType.Repaint)Render();
            GUI.DrawTexture(area,image);
            for(int i=0;i<bases.Length;i++)
                if(GUI.Button(new Rect(x+549+(i==7?0:i<3?i:i-3)*143,y+10+(i==7?80:i<3?0:40),140,36),bases[i],draft.body==i?t.PrimaryButton:t.Button)&&draft.body!=i)
                {draft=Appearance.Base(i,(draft.name=="Umbría"||draft.name=="Aren"||draft.name=="Nara"||draft.name=="Peregrino")?(i==7?"Umbría":i==5?"Aren":i==6?"Nara":"Peregrino"):draft.name);tab=1;closeUp=false;yaw=0;ResetMix();Refresh();}
            if(GUI.Button(new Rect(x+982,y+10,146,36),lights[lighting],t.Button))
            {lighting=(lighting+1)%3;dirty=true;}
            if(GUI.Button(new Rect(x+540,y+610,165,46),"Girar -",t.Button)){yaw-=45;dirty=true;}
            if(GUI.Button(new Rect(x+715,y+610,250,46),closeUp?"Ver cuerpo":"Ver rostro",t.Button)){closeUp=!closeUp;dirty=true;}
            if(GUI.Button(new Rect(x+975,y+610,165,46),"Girar +",t.Button)){yaw+=45;dirty=true;}
        }
        public void Dispose()
        {
            live?.Dispose();preview?.Dispose();
            if(camera)UnityEngine.Object.Destroy(camera.gameObject);
            if(subject)UnityEngine.Object.Destroy(subject);
            if(image)UnityEngine.Object.Destroy(image);
        }
    }
}
