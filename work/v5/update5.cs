using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\..\outputs\Thermite-V5\CAD\"); static Document translate(Application app,string name,int index=0){
var file=IO.Path.GetFullPath(@"imp\"+name+".step");
var tx=(TranslatorAddIn)app.ApplicationAddIns.ItemById["{90AF7F40-0C01-11D5-8E83-0010B541CD80}"];
var ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=IOMechanismEnum.kFileBrowseIOMechanism;
var opt=app.TransientObjects.CreateNameValueMap();var dat=app.TransientObjects.CreateDataMedium();dat.FileName=file;
if(tx.HasOpenOptions[dat,ctx,opt]){opt.Value["CheckDuringLoad"]=true;
if(index>=0){opt.Value["ImportAASP"]=true;opt.Value["ImportAASPIndex"]=index;}
opt.Value["ImportSurface"]=false;
}
object returned=null;tx.Open(dat,ctx,opt,out returned);return (Document)returned;
} public static void Go(Application app){a=app;init(app);tryclosed(app);chassis();dock5();string[] files={"Grove","Pigtail"};
foreach(string id in files){
var dd=(PartDocument)translate(app,id);
dd.UnitsOfMeasure.LengthUnits=UnitsTypeEnum.kMillimeterLengthUnits;
dd.PropertySets["Design Tracking Properties"]["Part Number"].Value=id;
dd.PropertySets["Design Tracking Properties"]["Description"].Value=id=="Interface"?"KiCad carrier 5A with six test points":id=="Radar"?"Ai-Thinker Rd-03D V2 fit model":id=="Compute"?"M5Stack K016-P2 controller including rechargeable battery":"Detachable cable to "+id;
P(id+" "+B(dd.ComponentDefinition.PreciseRangeBox)+" bodies "+dd.ComponentDefinition.SurfaceBodies.Count);
foreach(SurfaceBody body in dd.ComponentDefinition.SurfaceBodies)if(!body.IsSolid)P("OPEN "+body.Name);
dd.SaveAs(path+id+".ipt",false);dd.Close(true);
}} }
