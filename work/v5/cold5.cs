using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\..\outputs\Thermite-V5\CAD\");  public static void Go(Application app){path=@"C:\Users\anshi\Desktop\thermite\cad\v5\CAD\";
if(app.Documents.Count!=0)throw new Exception("Cold open needs an empty Inventor process.");
var opened=app.Documents.Open(path+"Thermite-V5.iam",false);
start(app);
P("Inventor "+app.SoftwareVersion.DisplayName+" / clean session / Desktop project");
int count=0;int cross=0;
foreach(Document dd in asm.AllReferencedDocuments){
 if(!dd.FullFileName.StartsWith(path,StringComparison.OrdinalIgnoreCase)){P("WRONG "+dd.FullFileName);cross++;}else count++;
}
P("Local referenced documents "+count+" / outside references "+cross);
P("Occurrences "+cd.Occurrences.Count);
foreach(string name in new string[]{"01 Complete","02 Inside","03 Radar cassette","04 Controller sled","05 Electronics","06 Wall face","07 Dock","08 Printed parts","09 Explode ready","10 Harnesses","11 Interface","12 Service window"}){
 reps[name].Activate();P(name+" active, visible "+cd.Occurrences.Cast<ComponentOccurrence>().Count(x=>x.Visible));
}
reps["01 Complete"].Activate();
check("Reopened on desktop",false);
asm.Close(true);
foreach(string test in new string[]{@"Keeper-options\Keeper-1p0.ipt",@"Keeper-options\Keeper-1p4.ipt",@"Keeper-options\Keeper-1p6.ipt","Pin-fit-test.ipt","Bench-tray.ipt"}){
 var dd=(PartDocument)app.Documents.Open(path+test,false);var q=dd.ComponentDefinition;
 if(!dd.Update2(false)||q.SurfaceBodies.Count!=1||!q.SurfaceBodies[1].IsSolid)throw new Exception(test+" incomplete");
 P("PASS  "+test);
 dd.Close(true);
}} }
