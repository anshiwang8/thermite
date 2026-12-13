using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO;
public partial class Run {
static double[] XEdge={8,110}, YEdge={8,84};
static double[] XSen={11,37}, YSen={37,67}, XHub={45.5,64.5}, YHub={31,69}, XCpu={73.5,108.5}, YCpu={26,74};
static void beginpart(byte r,byte g0,byte b,string label) {
 load();
 var cc=doc.ActiveAppearance.Duplicate("T5 "+label);
 ((ColorAssetValue)cc["generic_diffuse"]).Value=A.TransientObjects.CreateColor(r,g0,b);
 doc.ActiveAppearance=cc;
 try{doc.ActiveMaterial=A.AssetLibraries["Inventor Material Library"].MaterialAssets["Plastic, ABS"].CopyTo(doc);doc.ActiveAppearance=cc;}catch{}
}
static void closepart(string name,string desc) {
 if(!doc.Update2(false)||d.SurfaceBodies.Count!=1||!d.SurfaceBodies[1].IsSolid)throw new Exception(name+" invalid");
 foreach(PartFeature ft in d.Features)if(ft.HealthStatus!=HealthStatusEnum.kUpToDateHealth)throw new Exception(name+" unhealthy "+ft.Name);
 P(name+" / "+B(d.PreciseRangeBox)+" / "+d.Features.Count+" features / "+d.MassProperties.Volume*1000+" mm3");
 doc.PropertySets["Design Tracking Properties"]["Part Number"].Value="T5 "+name;
 doc.PropertySets["Design Tracking Properties"]["Description"].Value=desc;
 doc.PropertySets["Inventor Summary Information"]["Title"].Value=name;
 export((Document)doc,IO.Path.GetFullPath(@"mesh\"+name+".stl"));
 doc.SaveAs(path+name+".ipt",false);doc.Close(true);
}
static PlanarSketch pattern(string name,double z,double[] xx,double[] yy,double radius,string diameter=null) {
 var s=xy(name,z);xs=xx;ys=yy;circles(s,radius,diameter);return s;
}
static void polygon(PlanarSketch s,double[,] xyarr,bool flipX=false) {
 int n=xyarr.GetLength(0);
 SketchLine first=null,last=null;
 for(int i=0;i<n;i++){
  object st=last==null?(object)p((flipX?-1:1)*xyarr[0,0],xyarr[0,1]):last.EndSketchPoint;
  object en=i+1==n?(object)first.StartSketchPoint:p((flipX?-1:1)*xyarr[i+1,0],xyarr[i+1,1]);
  last=s.SketchLines.AddByTwoPoints(st,en);if(i==0)first=last;
 }
}
static PlanarSketch xz(string name,double y){
 WorkPlane wp=d.WorkPlanes[2];if(y!=0){wp=d.WorkPlanes.AddByPlaneAndOffset(wp,mm(y),false);wp.Name=name+" plane";wp.Visible=false;}
 var s=d.Sketches.Add(wp,false);s.Name=name;return s;
}
static void hex(PlanarSketch s,double across){
 double[,] v=new double[6,2];for(int i=0;i<6;i++){double theta=i*Math.PI/3;
 v[i,0]=(across/Math.Sqrt(3))*Math.Cos(theta);v[i,1]=(across/Math.Sqrt(3))*Math.Sin(theta);}
 polygon(s,v);
}
static void tryclosed(Application app){
 foreach(Document dd in app.Documents)if(dd.FullFileName=="")dd.Close(true);
}
}
