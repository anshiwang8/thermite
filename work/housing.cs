using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-V3\CAD\");  public static void Go(Application app){init(app);a=app;
load("Press-base");
P("features "+d.Features.Count);
if(d.Features.Count!=11)throw new Exception("unexpected feature count");
d.Features.HoleFeatures[1].Delete();
d.Features.ExtrudeFeatures[3].Delete();P("remaining "+d.Features.Count);
if (d.Features.Count!=9) throw new Exception("lost later features");
xs=new double[]{15,45};ys=new double[]{9,33};
param("CarrierHeight",9.2,"Distance from wall-facing base to underside of the carrier");
param("ModuleShelf",3.8,"Surface supporting the perimeter of the sensor");
var sk=xy("Keeper support pads",2);circles(sk,3.7);ext("Seats below retaining rails",sk,"3.2 mm",join);
sk=xy("Boss locations",5.2);circles(sk,2.7);ext("Four carrier supports 30 x 24",sk,"CarrierHeight - 5.2 mm",join);
sk=xy("Thread pilot pattern",9.2);circles(sk,.8);ext("M2 pilots - 1.6 diameter x 5.5 deep",sk,"5.5 mm",cut,false);
sk=xy("Front edge ledges",2);
foreach(double x in new double[]{20,40}){
 rect(sk,x-2,11.8,x+2,14.1,.25);rect(sk,x-2,27.9,x+2,30.2,.25);}
ext("Four module seats",sk,"ModuleShelf - 2 mm",join);
sk=xy("Sensor locating guides",2);
foreach(double x in new double[]{20,40}){rect(sk,x-2,11.8,x+2,13.2,.25);rect(sk,x-2,28.8,x+2,30.2,.25);}
rect(sk,3.65,17,5.2,25,.4);rect(sk,49.8,17,51.35,25,.4);
ext("Side and end stops",sk,"3.1 mm",join);
if(!doc.Update2(false))throw new Exception("base update");
P("volume "+d.MassProperties.Volume*1000);
export((Document)doc,IO.Path.GetFullPath(@"mesh\Housing.stl"));
finish("Press-base","Thermite V3 | Sensor locating ledges and 30 x 24 carrier mounts");
load();doc.ActiveAppearance=A.AssetLibraries["Inventor Material Library"].AppearanceAssets["Steel Blue"].CopyTo(doc);
sk=xy("Keeper profile");rect(sk,-19,-3.8,19,3.8,1.9);
ext("Keeper bar",sk,"3.8 mm",solid);
sk=xy("Captive tabs");foreach(double x in new double[]{-10,10})rect(sk,x-1.9,3.4,x+1.9,5.05,.3);
ext("Lips over bare module edges",sk,"3.8 mm",join);
sk=xy("Post clearance");xs=new double[]{-15,15};ys=new double[]{0};circles(sk,2.95);ext("Two post bores",sk,"4 mm",cut);
P("volume "+d.MassProperties.Volume*1000);export((Document)doc,IO.Path.GetFullPath(@"mesh\Keeper.stl"));finish("Keeper","Thermite V3 | Sensor retainer, use two opposed");} }
