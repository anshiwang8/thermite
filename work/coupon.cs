using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string src=@"C:\Users\anshi\Desktop\thermite\cad\v1\";static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-Drywall\")+"".Trim();  public static void Go(Application app){init(app);
load("Loading-tray");doc.ActiveAppearance=A.AssetLibraries["Inventor Material Library"].AppearanceAssets["Steel Blue"].CopyTo(doc);doc.Save();doc.Close(true);
load();xs=new double[]{0};ys=new double[]{0};
var s=xy("Sample body");rect(s,-9,-9,9,9,2);ext("Wall plate thickness",s,"3 mm",solid,false);
param("HeadSeatDiameter",11.2,"Match the Drywall-plate setting.");param("HeadSeatDepth",1.2,"Match the Drywall-plate setting.");param("PinGuideDiameter",1.25,"Match the Drywall-plate setting.");
s=xy("Seat");circles(s,5.6,"HeadSeatDiameter");ext("Head pocket",s,"HeadSeatDepth",cut,false);
s=xy("Guide");circles(s,.625,"PinGuideDiameter");ext("Shank guide",s,"4 mm",cut,false);
finish("Pin-fit-test","Single pin fit check - print first");a=app;var coupon=app.Documents.Open(path+"Pin-fit-test.ipt",false);P("coupon volume "+((PartDocument)coupon).ComponentDefinition.MassProperties.Volume*1000);export(coupon,IO.Path.GetFullPath(@"mesh\Pin-fit-test.stl"));coupon.Close(true);
} }
