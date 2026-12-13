using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO;
public partial class Run {
 static Application A; static TransientGeometry g; static PartDocument doc; static PartComponentDefinition d;
 static PartFeatureOperationEnum join=PartFeatureOperationEnum.kJoinOperation, cut=PartFeatureOperationEnum.kCutOperation,solid=PartFeatureOperationEnum.kNewBodyOperation;
 static PartFeatureExtentDirectionEnum up=PartFeatureExtentDirectionEnum.kPositiveExtentDirection,down=PartFeatureExtentDirectionEnum.kNegativeExtentDirection;
 static double[] xs={7,53},ys={7,35};
 static void init(Application app){A=app;g=A.TransientGeometry;}
 static Point2d p(double x,double y){return g.CreatePoint2d(x/10,y/10);}
 static void load(string name=null){
 doc=name==null?(PartDocument)A.Documents.Add(DocumentTypeEnum.kPartDocumentObject,"",false):(PartDocument)A.Documents.Open(path+name+".ipt",false);
 doc.UnitsOfMeasure.LengthUnits=UnitsTypeEnum.kMillimeterLengthUnits;
 d=doc.ComponentDefinition;
 }
 static string mm(double x){return x.ToString("0.#####",System.Globalization.CultureInfo.InvariantCulture)+" mm";}
 static void param(string id,double mmval,string note){
 var u=d.Parameters.UserParameters.AddByExpression(id,mm(mmval),UnitsTypeEnum.kMillimeterLengthUnits);u.Comment=note;}
 static void finish(string name,string desc){
 P(name+" - "+B(d.PreciseRangeBox)+" "+d.SurfaceBodies.Count+" bodies");
 if(!doc.Update2(false)||d.SurfaceBodies.Count!=1||!d.SurfaceBodies[1].IsSolid)throw new Exception(name+" invalid");
 foreach(PartFeature f in d.Features)P(f.Name+" "+f.HealthStatus+" "+B(f.RangeBox));
 doc.PropertySets["Design Tracking Properties"]["Part Number"].Value=name;
 doc.PropertySets["Design Tracking Properties"]["Description"].Value=desc;
 if(doc.FullFileName=="")doc.SaveAs(path+name+".ipt",false);else doc.Save();
 doc.Close(true);
 }
 static PlanarSketch xy(string name, double z=0){
 WorkPlane pl=d.WorkPlanes[3];if(z!=0){pl=d.WorkPlanes.AddByPlaneAndOffset(pl,mm(z),false);pl.Visible=false;pl.Name=name+" plane";}
 PlanarSketch s=d.Sketches.Add(pl,false);s.Name=name;return s;
 }
 static ExtrudeFeature ext(string name, PlanarSketch s,string distance, PartFeatureOperationEnum op, bool pos=true){
 var profile=s.Profiles.AddForSolid(true);
 var e=d.Features.ExtrudeFeatures.AddByDistanceExtent(profile,distance,pos?up:down,op);
 e.Name=name;return e;
 }
 static void circles(PlanarSketch sk,double rad,string expr=null){
 foreach(double x in xs)foreach(double y in ys){
 var c=sk.SketchCircles.AddByCenterRadius(p(x,y),rad/10);sk.GeometricConstraints.AddGround((SketchEntity)c.CenterSketchPoint);
 if(expr!=null){
 var dim=sk.DimensionConstraints.AddDiameter((SketchEntity)c,p(x+(x<30?-1:1)*(rad+4),y+(y<21?-1:1)*(rad+3)));
 dim.Parameter.Expression=expr;
 } else {var dim=sk.DimensionConstraints.AddDiameter((SketchEntity)c,p(x+rad+2,y+rad+2));dim.Parameter.Expression=mm(rad*2);}
 }
 }
 static void rect(PlanarSketch s,double x0,double y0,double x1,double y1,double r) {
 if(r<=0){s.SketchLines.AddAsTwoPointRectangle(p(x0,y0),p(x1,y1));return;}
 var l=s.SketchLines;var a=s.SketchArcs;var b=l.AddByTwoPoints(p(x0+r,y0),p(x1-r,y0));var br=a.AddByCenterStartEndPoint(p(x1-r,y0+r),b.EndSketchPoint,p(x1,y0+r));
 var rt=l.AddByTwoPoints(br.EndSketchPoint,p(x1,y1-r));var tr=a.AddByCenterStartEndPoint(p(x1-r,y1-r),rt.EndSketchPoint,p(x1-r,y1));
 var top=l.AddByTwoPoints(tr.EndSketchPoint,p(x0+r,y1));var tl=a.AddByCenterStartEndPoint(p(x0+r,y1-r),top.EndSketchPoint,p(x0,y1-r));
 var lt=l.AddByTwoPoints(tl.EndSketchPoint,p(x0,y0+r));a.AddByCenterStartEndPoint(p(x0+r,y0+r),lt.EndSketchPoint,b.StartSketchPoint);
 }
 static void shift(PlanarSketch sk,Func<Point2d,bool> fn,double x,double y){
 var obs=A.TransientObjects.CreateObjectCollection();foreach(SketchPoint pt in sk.SketchPoints)if(fn(pt.Geometry))obs.Add(pt);
 sk.MoveSketchObjects(obs,g.CreateVector2d(x/10,y/10));
 }
 static void plate(){
 load("Drywall-plate");
 if(d.Features.Count!=8)throw new Exception("plate already changed");
 for(int i=5;i>=3;i--)d.Features.ExtrudeFeatures[i].Delete();
 shift(d.Sketches[1],pt=>pt.Y>5,0,-18);
 shift(d.Sketches[2],pt=>pt.X<3,3,0);shift(d.Sketches[2],pt=>pt.X>3,-3,0);
 doc.Update2(false);
 d.Features.ExtrudeFeatures[1].Name="Compact plate 80 x 50 x 3";
 d.Features.ExtrudeFeatures[2].Name="Open center 32 x 28";
 param("HeadSeatDiameter",11.2,"Nominal head OD 10.4 mm. Allow clearance for the rim.");
 param("HeadSeatDepth",1.2,"Measure the full height of the head. Keep some axial play under the base.");
 param("PinGuideDiameter",1.25,"Finish after printing to fit a round 1.04 mm shank.");
 var s=xy("Four seats on 46 x 28 centers");circles(s,5.6,"HeadSeatDiameter");ext("Capture heads under case",s,"HeadSeatDepth",cut,false);
 s=xy("Pin centers");circles(s,.625,"PinGuideDiameter");ext("Four through guides",s,"4 mm",cut,false);
 finish("Drywall-plate","Thermite | Compact twin-latch plate, four captive thumbtack seats");
 }
 static void basecase(){
 load("Press-base");
 param("ColumnDiameter",5.4,"Clear of PCB and lid alignment ribs.");
 param("ColumnTopGap",.2,"Gap below the lid when relaxed.");
 var s=xy("Pressure supports",2);circles(s,2.7,"ColumnDiameter");ext("Four load columns under lid",s,"16 mm - ColumnTopGap",join);
 finish("Press-base","Thermite | Twin release arms and four compression supports");
 }
 static void lid(){
 load("Press-lid");
 param("MarkDepth",0.4,"Deboss on front. Print with marked face down.");
 var s=xy("Four pressure rings",2.4);circles(s,3.65);circles(s,2.65);ext("Recessed press marks",s,"MarkDepth",cut,false);
 finish("Press-lid","Thermite | Snap lid with four pressure marks");
 }
 static void pin(){
 load();
 var lib=A.AssetLibraries["Inventor Material Library"];
 doc.ActiveMaterial=(Asset)lib.MaterialAssets["Steel, Carbon"].CopyTo(doc);
 doc.ActiveAppearance=lib.AppearanceAssets["Brass - Satin"].CopyTo(doc);
 var sk=d.Sketches.Add(d.WorkPlanes[2],false);sk.Name="Purchased tack envelope - 7.94 under head";
 var pts=new double[,]{{0,0},{4.9,0},{5.2,-.3},{5.2,-.85},{5.05,-1},{.52,-1},{.52,-7.24},{0,-8.94}};
 SketchLine first=null,last=null;
 for(int i=0;i<pts.GetLength(0);i++){
 object st=last==null?(object)p(0,0):last.EndSketchPoint;object en=i==7?(object)first.StartSketchPoint:p(pts[i+1,0],pts[i+1,1]);last=sk.SketchLines.AddByTwoPoints(st,en);if(i==0)first=last;}
 var f=d.Features.RevolveFeatures.AddFull(sk.Profiles.AddForSolid(),last,solid);f.Name="Flat steel thumbtack - reference only";
 finish("Thumbtack","Purchased steel thumbtack, 5/16 inch x #19. Check actual head profile.");
 }
 static void tray(){
 load();doc.ActiveAppearance=A.AssetLibraries["Inventor Material Library"].AppearanceAssets["Orange"].CopyTo(doc);
 var sk=xy("Rounded tray outline");rect(sk,-12.5,-6.5,72.5,48.5,6.5);ext("Tray floor",sk,"2 mm",solid);
 sk=xy("Rim",2);rect(sk,-12.5,-6.5,72.5,48.5,6.5);rect(sk,-10.45,-4.45,70.45,46.45,4.45);ext("Locating lip",sk,"10.4 mm",join);
 sk=xy("Finger access",12.4);rect(sk,-14,8,-9,34,0);rect(sk,69,8,74,34,0);ext("Opposed finger slots",sk,"9.8 mm",cut,false);
 sk=xy("Supports with blind wells",2);circles(sk,8.6);circles(sk,4);ext("Four seating rings",sk,"8.4 mm",join);
 sk=xy("Side ledges",2);rect(sk,-10.45,1,-4,7,1);rect(sk,64,1,70.45,7,1);rect(sk,-10.45,35,-4,41,1);rect(sk,64,35,70.45,41,1);ext("Support below clip rails",sk,"8.4 mm",join);
 finish("Loading-tray","Thermite | Bench stand with four blind wells, remove before mounting");
 }
}
