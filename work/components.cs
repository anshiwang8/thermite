using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V3\CAD\"); static Document translate(Application app,string name,int index=0){
var file=IO.Path.GetFullPath(@"imp\"+name+".step");
var tx=(TranslatorAddIn)app.ApplicationAddIns.ItemById["{90AF7F40-0C01-11D5-8E83-0010B541CD80}"];
var ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=IOMechanismEnum.kFileBrowseIOMechanism;
var opt=app.TransientObjects.CreateNameValueMap();var dat=app.TransientObjects.CreateDataMedium();dat.FileName=file;
if(tx.HasOpenOptions[dat,ctx,opt]){opt.Value["CheckDuringLoad"]=true;
if(index>=0){opt.Value["ImportAASP"]=true;opt.Value["ImportAASPIndex"]=index;}
opt.Value["ImportSurface"]=false;
}
object returned=null;tx.Open(dat,ctx,opt,out returned);return (Document)returned;
} public static void Go(Application app){foreach(string tag in new string[]{"Board","Sensor"}){
var doc=(PartDocument)translate(app,tag);doc.UnitsOfMeasure.LengthUnits=UnitsTypeEnum.kMillimeterLengthUnits;var d=doc.ComponentDefinition;P(tag+" "+d.SurfaceBodies.Count+" "+B(d.PreciseRangeBox));
int i=0;int bad=0;
var library=app.AssetLibraries["Inventor Material Library"];
var labels=new string[]{"C1","C4","C3","R1","U1","R3","D1 lens","D1 K","D1 A","D2","C2","R5","R2","R4"};
foreach(SurfaceBody b in d.SurfaceBodies){
 i++;if(!b.IsSolid){P("Open "+b.Name);bad++;}
 if(tag=="Board"){
 string name=i<=14?labels[i-1]:(i==d.SurfaceBodies.Count?"Substrate":"Copper "+(i-14));
 b.Name=name;if(i<16||i==d.SurfaceBodies.Count)P(name+" "+B(b.RangeBox)+" "+b.Appearance.DisplayName);
 }else{b.Name=i==1?"Rd-03D board":i<9?"Service pad "+(i-1):"Module detail "+(i-8);}
}
P("open bodies "+bad);
string n=tag=="Board"?"KiCad-carrier":"Rd-03D-V2";
doc.PropertySets["Design Tracking Properties"]["Part Number"].Value=n;
doc.PropertySets["Design Tracking Properties"]["Description"].Value=tag=="Board"?"KiCad 10 | Rev 3A | carrier and components":"Rd-03D V2 | purchased module representation";
doc.SaveAs(path+n+".ipt",false);doc.Close(true);
}} }
