using Inventor; using System;
public partial class Run {
static void front(){
 beginpart(178,207,201,"fog");
 param("FrontThickness",3.2,"Printed face against the build plate.");
 param("FaceDetail",.6,"Engraving depth.");
 param("M3Clear",3.6,"Clearance bore for M3 head screws.");
 var s=xy("Cover outline");rect(s,0,0,118,92,8);
 ext("Protective face",s,"FrontThickness",solid);
 s=xy("Controller opening");rect(s,68.6,11,113.4,79,5.2);
 ext("Full service window",s,"FrontThickness",cut);
 s=xy("Charging lead approach");rect(s,80,-4,102,14.4,2);
 ext("USB cable access",s,"FrontThickness",cut);
 s=pattern("M3 seat entries",3.2,XEdge,YEdge,3.5);
 var e=d.Features.ExtrudeFeatures.AddByDistanceExtent(s.Profiles.AddForSolid(true),"1.7 mm",down,cut,"-45 deg");
 e.Name="90 degree flush seats";
 s=pattern("M3 clearance",0,XEdge,YEdge,1.8,"M3Clear");
 ext("Four through holes",s,"FrontThickness",cut);
 s=xy("UP mark toward HAT end",3.2);
 polygon(s,new double[,]{{24,84},{17.4,77.4},{19.35,75.45},{24,80.1},{28.65,75.45},{30.6,77.4}});
 ext("Orientation chevron",s,"FaceDetail",cut,false);
 s=xy("Signal mark",3.2);
 foreach(int i in new int[]{-3,-2,-1,0,1,2,3}){
  double h=new double[]{12,6,8,3.5}[Math.Abs(i)];
  rect(s,33.6+i*5,46-h,36.4+i*5,46+h,1.25);
 }
 ext("Seven relief lines",s,"FaceDetail",cut,false);
 s=xy("Press area marks",3.2);
 foreach(double x in new double[]{8,110})foreach(double y in new double[]{8,84}){
 var c=s.SketchCircles.AddByCenterRadius(p(x,y),.545);
 s.SketchCircles.AddByCenterRadius(p(x,y),.45);}
 ext("Outer load rings",s,"FaceDetail",cut,false);
 s=xy("Location ridge",0);
 rect(s,4.4,15,6.6,77,.9);rect(s,15,83.5,38.5,86,1.1);rect(s,46,83.5,64,86,1.1);
 rect(s,15,6,38,8.4,1.1);rect(s,46,6,65,8.4,1.1);
 ext("Stiffening ribs",s,"3.2 mm",join,false);
 closepart("Faceplate","V5 | Raised perimeter, service window and UP mark. Print outer face on bed.");
}
static void dock5(){
 beginpart(237,150,47,"amber");
 param("Plate",3,"Thickness behind back face.");
 param("PinSeat",11.2,"Check head diameter with coupon.");
 param("HeadDepth",1.2,"Measure real hardware, allow slight head play.");
 param("PinDiameter",1.25,"Size to measured tack after printing.");
 param("LatchWidth",24,"Side latches centered at y46.");
 var s=xy("Wall plate perimeter and window",-3);rect(s,-4,-3,122,95,10);rect(s,13.6,14,104.4,78,5);
 ext("Open frame",s,"Plate",solid);
 s=pattern("Head positions",0,XEdge,YEdge,5.6,"PinSeat");ext("Head pockets",s,"HeadDepth",cut,false);
 s=pattern("Guides",0,XEdge,YEdge,.625,"PinDiameter");ext("Four through pin guides",s,"Plate",cut,false);
 s=xy("Bottom and top alignment");
 foreach(double x in new double[]{13.5,87})foreach(double y in new double[]{-2.6,92.45})rect(s,x,y,x+17.5,y+2.15,.85);
 ext("Horizontal guides",s,"4.2 mm",join);
 s=xy("Side edges");
 foreach(double x in new double[]{-3.2,118.45})foreach(double y in new double[]{13,66})rect(s,x,y,x+2.75,y+13,1.05);
 ext("Side guides",s,"4.2 mm",join);
 s=xz("Twin snap profiles",34);
 double[,] arm={{-3.55,0},{-.45,0},{-.45,17.6},{1.1,17.6},{1.1,18.55},{-.45,20.55},{-.45,21.8},{-3.95,21.8},{-3.95,20.55},{-2.25,18.85},{-2.25,1.30}};
 polygon(s,arm,true);for(int i=0;i<arm.GetLength(0);i++)arm[i,0]=118-arm[i,0];polygon(s,arm,true);
 ext("Twin release ears and entry slopes",s,"LatchWidth",join);
 closepart("Snap-dock","V5 | Four captive steel tacks in assembled state, two outward release tabs.");
}
static void tray5(){
 beginpart(104,148,157,"bench");
 var s=xy("Tray outline and opening");rect(s,-6.95,-5.95,124.95,97.95,12.95);rect(s,18,18,100,74,5);
 ext("Tray base",s,"2.4 mm",solid);
 s=xy("Lip",2.4);rect(s,-6.95,-5.95,124.95,97.95,12.95);rect(s,-4.55,-3.55,122.55,95.55,10.55);
 ext("Dock location",s,"10.2 mm",join);
 s=xy("Side access",12.6);rect(s,-9,27,-3.5,65,0);rect(s,121.5,27,127,65,0);
 ext("Release cutaways",s,"10.2 mm",cut,false);
 s=pattern("Supports around pins",2.4,XEdge,YEdge,8.5);circles(s,3.8);
 ext("Four blind wells",s,"7.8 mm",join);
 s=xy("Latch loading supports",2.4);rect(s,-4.55,28,6,64,1.5);rect(s,112,28,122.55,64,1.5);
 ext("Dock side ledges",s,"7.8 mm",join);
 closepart("Bench-tray","V5 | Seat dock on tray while fitting tacks. Remove before wall use.");
}
static void fasteners(){
 beginpart(190,199,207,"nickel");
 var s=xz("Flush screw profile",0);
 var v=new double[,]{{0,0},{3,0},{1.5,-1.5},{1.5,-2.40},{1.19,-2.60},{1.19,-7.8},{.98,-8},{0,-8}};
 polygon(s,v);var l=s.SketchLines[s.SketchLines.Count];d.Features.RevolveFeatures.AddFull(s.Profiles.AddForSolid(),l,solid).Name="M3 x 8 tapped region shown at root diameter";
 s=xy("2 mm hex");hex(s,2);ext("Socket",s,"1.05 mm",cut,false);
 closepart("M3x8","M3 x 8 90 degree countersunk screw reference. Tapped section shown at root diameter.");
 beginpart(235,233,219,"nylon");
 s=xy("M2 root",-10);s.SketchCircles.AddByCenterRadius(p(0,0),.077);ext("Simplified tapped length",s,"4 mm",solid);
 s=xy("Shoulder",-6);s.SketchCircles.AddByCenterRadius(p(0,0),.1);ext("M2 envelope",s,"6 mm",join);
 s=xy("Head");s.SketchCircles.AddByCenterRadius(p(0,0),.2);ext("Head height",s,"1.5 mm",join);
 s=xy("Slot",1.5);rect(s,-.32,-2.2,.32,2.2,0);ext("Slotted drive",s,".7 mm",cut,false);
 closepart("Nylon-M2x10","Nylon M2 x 10 slotted screw, tapped portion shown at minor diameter.");
}
}
