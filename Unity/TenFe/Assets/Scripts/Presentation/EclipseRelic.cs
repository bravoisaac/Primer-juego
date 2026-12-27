using System.Collections.Generic;
using UnityEngine;

namespace TenFe
{
    // Only the FBX ships. Both sides of the altar share meshes and materials.
    public sealed class EclipseRelic : MonoBehaviour
    {
        readonly Dictionary<string,Material> palette = new Dictionary<string,Material>();
        public bool Ready { get; private set; }

        public void Install(Transform altar)
        {
            if (Ready) return;
            var asset = Resources.Load<GameObject>("TenFe/Eclipse");
            if (!asset) { Debug.LogError("Missing Eclipse FBX"); return; }
            foreach (int side in new[] {-1,1})
            {
                var root = Instantiate(asset, altar.position + new Vector3(side*3.6f,.024f,1.4f),
                    Quaternion.Euler(0,side*14,0),transform);
                var group = root.GetComponent<LODGroup>() ?? root.AddComponent<LODGroup>();
                var levels = new LOD[3];
                var thresholds = new[] {.20f,.085f,.012f};
                var renderers = root.GetComponentsInChildren<MeshRenderer>(true);
                for (int i=0; i<3; i++)
                {
                    int level = i;
                    var r = System.Array.Find(renderers, x => x.name == "Eclipse_LOD"+level);
                    if (!r || r.sharedMaterials.Length != 4 || Mathf.Abs(r.bounds.size.y-2.129f)>.06f)
                    { Debug.LogError("Eclipse FBX hierarchy, materials or scale"); return; }
                    var materials = r.sharedMaterials;
                    for (int j=0;j<materials.Length;j++) materials[j]=Surface(materials[j].name);
                    r.sharedMaterials=materials;
                    levels[i]=new LOD(thresholds[i],new Renderer[]{r});
                }
                group.SetLODs(levels);
                group.RecalculateBounds();
                var baseShape=root.AddComponent<CapsuleCollider>();
                baseShape.center=Vector3.up*.48f;
                baseShape.radius=.34f;
                baseShape.height=.96f;
                var disk=root.AddComponent<BoxCollider>();
                disk.center=Vector3.up*1.39f;
                disk.size=new Vector3(1.07f,1.07f,.24f);
            }
            Ready=palette.Count==4;
        }

        Material Surface(string key)
        {
            if (palette.TryGetValue(key,out var m)) return m;
            m=new Material(Shader.Find("Standard")) { name=key, enableInstancing=true };
            Color tint;
            float metal, gloss;
            switch(key)
            {
                case "Auric": tint=new Color(.65f,.31f,.083f); metal=.84f; gloss=.74f; break;
                case "Verdigris": tint=new Color(.042f,.24f,.21f); metal=.56f; gloss=.64f; break;
                case "Ember":
                    tint=new Color(1,.2f,.018f); metal=.24f; gloss=.75f;
                    m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor",tint*2.6f); break;
                default:
                    if(key!="Basalt") Debug.LogError("Unexpected Eclipse material "+key);
                    tint=new Color(.029f,.057f,.073f); metal=.22f; gloss=.62f; break;
            }
            m.color=tint.gamma;
            m.SetFloat("_Metallic",metal);
            m.SetFloat("_Glossiness",gloss);
            palette.Add(key,m);
            return m;
        }
        void OnDestroy() { foreach (var m in palette.Values) Destroy(m); }
    }
}
