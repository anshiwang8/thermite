using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\..\outputs\Thermite-V5\CAD\");  public static void Go(Application app){app0=app;design();check("Installed",true);setPar("PinFloat",-.2);check("Loose pins");setPar("PinFloat",0);setPar("Explode",14);check("Separated");setPar("Explode",0);
var m=tg.CreateMatrix();m.SetTranslation(tg.CreateVector(0,0,-1.32));var tr=cd.Occurrences.Add(path+"Bench-tray.ipt",m);tr.Grounded=true;
try{check("With tray");}finally{tr.Delete();}
perspectives();check("Final with cover");asm.SaveAs(path+"Thermite-V5.iam",false);asm.Save2(false);export((Document)asm,path+"Thermite-V5.step",true);
P("Referenced documents "+asm.AllReferencedDocuments.Count);
asm.Close(true);} }
