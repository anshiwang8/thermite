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
} public static void Go(Application app){var doc=translate(app,"Finished",-1);
P(doc.DocumentType);
if(doc is AssemblyDocument){var d=((AssemblyDocument)doc).ComponentDefinition;var list=app.TransientObjects.CreateObjectCollection();
P("STEP top level occurrences "+d.Occurrences.Count+" "+B(d.PreciseRangeBox));int count=0,open=0;
foreach(ComponentOccurrence o in d.Occurrences){P(o.Name+" "+B(o.PreciseRangeBox));list.Add(o);}
foreach(ComponentOccurrence o in d.Occurrences.AllLeafOccurrences)foreach(SurfaceBody b in ((PartComponentDefinition)o.Definition).SurfaceBodies){count++;if(!b.IsSolid)open++;}
P("Bodies "+count+" open "+open);var res=d.AnalyzeInterference(list);P("Interferences "+res.Count);foreach(InterferenceResult ir in res)P(ir.OccurrenceOne.Name+" / "+ir.OccurrenceTwo.Name+" "+ir.Volume*1000);
}doc.Close(true);} }
