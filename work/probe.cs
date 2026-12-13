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
} public static void Go(Application app){var doc=translate(app,"Carrier");P(doc.DocumentType+" "+doc.FullFileName);if(doc is PartDocument){var d=((PartDocument)doc).ComponentDefinition;P(d.SurfaceBodies.Count+" "+B(d.PreciseRangeBox));int i=0;foreach(SurfaceBody b in d.SurfaceBodies){if(i++<10||b.RangeBox.MaxPoint.Z>.18|| b.RangeBox.MinPoint.Z<-.65)P(b.Name+" "+B(b.RangeBox)+" "+b.IsSolid+" "+b.Appearance.DisplayName);}}else{var cd=((AssemblyDocument)doc).ComponentDefinition;P("occ "+cd.Occurrences.Count);foreach(ComponentOccurrence o in cd.Occurrences)P(o.Name+" "+B(o.PreciseRangeBox));}doc.Close(true);} }
