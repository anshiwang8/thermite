using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V4\CAD\");  public static void Go(Application app){app.Documents.Open(path+"Thermite-V4.iam",false);start(app);reps[1].Activate();occ("Carrier").Delete();occ("Cables").Delete();
add("Board4","Carrier",30,21,9.2,"1");
add("Harness","Cables",0,0,0,"1");
add("Radio","Radio",28,21,20.4,"3.3");
add("M2x4","Bolt A",42.6,13,18,"2.5");
add("M2x4","Bolt B",42.6,29,18,"2.5");
asm.PropertySets["Design Tracking Properties"]["Part Number"].Value="Thermite V4";
asm.PropertySets["Design Tracking Properties"]["Description"].Value="Rd-03D V2 and StickC-Plus2 | battery-powered Wi-Fi prototype";
configure();check("Installed",true);setPar("PinFloat",-.2);check("Free tacks");setPar("PinFloat",0);setPar("Explode",16);check("Exploded");setPar("Explode",0);
reps["01 Closed"].Activate();asm.Save2(false);asm.Close(true);} }
