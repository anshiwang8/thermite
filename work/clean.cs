using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string src=@"C:\Users\anshi\Desktop\thermite\cad\v1\";static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-Drywall\")+"".Trim();  public static void Go(Application app){
app.Documents.Open(path+"Thermite.iam",false);start(app); P(cd.RepresentationsManager.ActiveDesignViewRepresentation.Name);check("Clean reopen");
for(int i=2;i<=8;i++){var v=reps[i];double w,h;v.Camera.GetExtents(out w,out h);P(v.Name+" "+Pt(v.Camera.Eye)+" extents "+w+" "+h);}
foreach(Asset asset in app.AssetLibraries["Inventor Material Library"].AppearanceAssets)if(asset.DisplayName.Contains("Blue")||asset.DisplayName.Contains("Gray")||asset.DisplayName.Contains("Teal"))P(asset.DisplayName);
asm.Close(true);P(app.Documents.Count);
} }
