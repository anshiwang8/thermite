using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V4\CAD\");  public static void Go(Application app){init(app);a=app;foreach(Document dd in app.Documents)if(dd.FullFileName=="")dd.Close(true);load();
doc.ActiveMaterial=A.AssetLibraries["Inventor Material Library"].MaterialAssets["Steel, Carbon"].CopyTo(doc);
var sk=xy("M2 head");sk.SketchCircles.AddByCenterRadius(p(0,0),.19);ext("Head",sk,"2 mm",solid,false);
sk=xy("M2 nominal major diameter");sk.SketchCircles.AddByCenterRadius(p(0,0),.10);ext("M2 x 4",sk,"4 mm",join);
sk=xy("1.5 hex",-2);SketchLine first=null,last=null;for(int i=0;i<6;i++){double r=.75/Math.Cos(Math.PI/6),t=i*Math.PI/3,u=(i+1)*Math.PI/3;last=sk.SketchLines.AddByTwoPoints(i==0?(object)p(r*Math.Cos(t),r*Math.Sin(t)):last.EndSketchPoint,i==5?(object)first.StartSketchPoint:p(r*Math.Cos(u),r*Math.Sin(u)));if(i==0)first=last;}
ext("Socket",sk,"1 mm",cut);
export((Document)doc,IO.Path.GetFullPath(@"mesh\S4.stl"));finish("M2x4","Controller screw | confirm engagement on sample");} }

