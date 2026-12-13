using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V3\CAD\");  public static void Go(Application app){path=@"C:\Users\anshi\Desktop\thermite\cad\v3\CAD\";
app.Documents.Open(path+"Thermite-V3.iam",false);start(app);P("References: "+asm.AllReferencedDocuments.Count);
foreach(Document dd in asm.AllReferencedDocuments){if(!dd.FullFileName.StartsWith(path))throw new Exception(dd.FullFileName);}
P("active: "+cd.RepresentationsManager.ActiveDesignViewRepresentation.Name);
reps["01 Closed"].Activate();check("Desktop with lid");reps["02 Inside"].Activate();P("Lid visible? "+cd.Occurrences[2].Visible);
P("views: "+reps.Count);asm.Close(true);P("open documents "+app.Documents.Count);} }
