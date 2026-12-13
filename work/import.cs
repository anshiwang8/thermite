using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string src=@"C:\Users\anshi\Desktop\thermite\cad\v1\";static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-Drywall\")+"".Trim();  public static void Go(Application app){
var file=IO.Path.GetFullPath("return\\roundtrip.step");
var tx=(TranslatorAddIn)app.ApplicationAddIns.ItemById["{90AF7F40-0C01-11D5-8E83-0010B541CD80}"];
var ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=IOMechanismEnum.kFileBrowseIOMechanism;
var opt=app.TransientObjects.CreateNameValueMap();var dat=app.TransientObjects.CreateDataMedium();dat.FileName=file;
if(tx.HasOpenOptions[dat,ctx,opt])opt.Value["CheckDuringLoad"]=true;
object returned=null;tx.Open(dat,ctx,opt,out returned);
var doc=(AssemblyDocument)returned;
P("STEP import occurrences "+doc.ComponentDefinition.Occurrences.Count+" range: "+B(doc.ComponentDefinition.PreciseRangeBox));
var objs=app.TransientObjects.CreateObjectCollection();
foreach(ComponentOccurrence o in doc.ComponentDefinition.Occurrences){objs.Add(o);var d=(PartComponentDefinition)o.Definition;P(o.Name+" "+d.SurfaceBodies.Count+" solid "+d.SurfaceBodies[1].IsSolid+" "+B(o.PreciseRangeBox));}
P("Interferences: "+doc.ComponentDefinition.AnalyzeInterference(objs).Count);
doc.Close(true);
}}
