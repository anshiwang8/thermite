using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string src=@"C:\Users\anshi\Desktop\thermite\cad\v1\";static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-Drywall\")+"".Trim();  public static void Go(Application app){
P("open "+app.Documents.Count);
path=@"C:\Users\anshi\Desktop\thermite\cad\v2\";
app.Documents.Open(path+"Thermite.iam",false);start(app);
foreach(Document doc in asm.AllReferencedDocuments){
 P(doc.FullFileName+" dirty "+doc.Dirty);if(!doc.FullFileName.StartsWith(path))throw new Exception("external reference");}
check("Desktop",true);P("view "+reps["05 Wall side"].Name+" "+Pt(reps["05 Wall side"].Camera.Eye));P(reps["06 Pin seats"].Name);
asm.Close(true);P("Remaining documents "+app.Documents.Count);
} }
