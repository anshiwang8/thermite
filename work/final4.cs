using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V4\CAD\");  public static void Go(Application app){app.Documents.Open(path+"Thermite-V4.iam",false);start(app);reps["01 Closed"].Activate();check("Installed",true);setPar("PinFloat",-.2);check("Free tacks");setPar("PinFloat",0);setPar("Explode",16);check("Exploded");setPar("Explode",0);
var m=tg.CreateMatrix();m.SetTranslation(tg.CreateVector(0,0,-1.34));var tr=cd.Occurrences.Add(path+"Loading-tray.ipt",m);tr.Grounded=true;
try{check("Seated in tray");}finally{tr.Delete();}
reps["01 Closed"].Activate();check("Closed for export");
export((Document)asm,path+"Thermite-V4.step",true);
reps["01 Closed"].Activate();asm.Save2(false);
P("Saved "+asm.FullFileName);foreach(Document doc in asm.AllReferencedDocuments)P(doc.FullFileName);
asm.Close(true);P("Open: "+app.Documents.Count);} }
