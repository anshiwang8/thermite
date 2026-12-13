using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V4\CAD\");  public static void Go(Application app){init(app);a=app;
load("Press-lid");d.Features.ExtrudeFeatures[2].Delete();doc.Update2(false);
param("RadioHoleDiameter",2.5,"M2 clearance, 16 mm center distance. Verify against controller.");
var sk=xy("K016 P2 back inserts");
foreach(double y in new[]{13.0,29.0}){
 var c=sk.SketchCircles.AddByCenterRadius(p(42.6,y),.125);sk.GeometricConstraints.AddGround((SketchEntity)c.CenterSketchPoint);
 var dim=sk.DimensionConstraints.AddDiameter((SketchEntity)c,p(45.6,y+3));dim.Parameter.Expression="RadioHoleDiameter";
}
ext("Controller through holes",sk,"3 mm",cut);
export((Document)doc,IO.Path.GetFullPath(@"mesh\Lid4.stl"));
finish("Press-lid","Thermite V4 | Radio lid, M2 pair at 16 mm pitch");
load();
doc.ActiveMaterial=A.AssetLibraries["Inventor Material Library"].MaterialAssets["Steel, Carbon"].CopyTo(doc);
sk=xy("M2 head");sk.SketchCircles.AddByCenterRadius(p(0,0),.19);ext("Head",sk,"2 mm",solid,false);
sk=xy("M2 nominal major diameter");sk.SketchCircles.AddByCenterRadius(p(0,0),.10);ext("M2 x 4",sk,"4 mm",join);
sk=xy("1.5 hex",-2);for(int i=0;i<6;i++){double r=.75/Math.Cos(Math.PI/6),t=i*Math.PI/3,u=(i+1)*Math.PI/3;sk.SketchLines.AddByTwoPoints(p(r*Math.Cos(t),r*Math.Sin(t)),p(r*Math.Cos(u),r*Math.Sin(u)));}
ext("Socket",sk,"1 mm",cut);
export((Document)doc,IO.Path.GetFullPath(@"mesh\S4.stl"));finish("M2x4","Controller screw | confirm engagement on sample");} }
