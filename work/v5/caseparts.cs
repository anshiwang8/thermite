using Inventor; using System; using System.Linq;
public partial class Run {
static void chassis(){
 beginpart(34,69,81,"deep teal");
 param("Floor",2.4,"Uniform unfilled polymer behind the antenna. Dimensions in millimetres.");
 param("RimLevel",22.4,"Top face for the front cover.");
 param("SledLevel",5.4,"Common underside datum for the two inserts and interface board.");
 param("M2Pilot",1.6,"Finish to suit M2 x 0.4 taps after printing.");
 param("M3Pilot",2.5,"Finish to suit M3 x 0.5 taps.");
 var s=xy("118 x 92 outline");rect(s,0,0,118,92,8);
 ext("Uniform back",s,"Floor",solid);
 s=xy("Perimeter",2.4);rect(s,0,0,118,92,8);rect(s,3.6,2.8,114.4,89.2,5.2);
 ext("Side walls",s,"RimLevel - Floor",join);
 s=pattern("Load paths",2.4,XEdge,YEdge,5.65);
 ext("Four load posts",s,"RimLevel - Floor",join);
 s=pattern("Front screws",22.4,XEdge,YEdge,1.25,"M3Pilot");
 ext("M3 cover pilots",s,"9 mm",cut,false);
 s=pattern("Radar mounts",2.4,XSen,YSen,3.35);
 ext("Removable cassette supports",s,"SledLevel - Floor",join);
 s=pattern("Bridge supports",2.4,XHub,YHub,3.2);
 ext("Carrier spacers",s,"SledLevel - Floor",join);
 s=pattern("Controller mounts",2.4,XCpu,YCpu,3.3);
 ext("Controller sled supports",s,"SledLevel - Floor",join);
 s=pattern("Radar pilot centers",5.4,XSen,YSen,.8,"M2Pilot");
 ext("M2 cassette pilot depth",s,"4.6 mm",cut,false);
 s=pattern("Board pilot centers",5.4,XHub,YHub,.8,"M2Pilot");
 ext("M2 carrier pilot depth",s,"4.2 mm",cut,false);
 s=pattern("Sled pilot centers",5.4,XCpu,YCpu,.8,"M2Pilot");
 ext("M2 sled pilot depth",s,"4 mm",cut,false);
 s=xy("USB service slot",22.4);rect(s,80,-1,102,4.25,1);
 ext("Open approach to the ports",s,"12.8 mm",cut,false);
 s=xy("Snap receiver pockets",17.2);
 rect(s,-1,32.6,1.8,59.4,.5);rect(s,116.2,32.6,119,59.4,.5);
 ext("Latch seats",s,"3.9 mm",cut);
 s=xy("Bezel support at the sensor boundary",2.4);
 rect(s,40.45,79.6,43.45,89.5,.75);rect(s,40.45,2.5,43.45,9,.75);
 rect(s,66.9,79.6,69.9,89.5,.75);
 ext("Top and bottom bracing",s,"RimLevel - Floor",join);
 closepart("Chassis","V5 | Radar left, interface in the middle and compute on the right. Wall face on bed.");
}
static void cassette(){
 beginpart(25,135,130,"mineral");
 param("CarrierFloor",2,"Only the board ends and two local shelves bear against the front face.");
 param("Fence",1.6,"Seat height above the supports. Use the keeper for the measured board.");
 param("KeeperClearance",2.6,"Common screw passage.");
 param("RegisterPocket",5.2,"Diametral clearance 0.4 over a 4.8 mm keeper collar.");
 param("PocketDepth",1.2,"Leave 0.4 mm at the bottom for a flush rim.");
 var s=xy("Full width component relief");rect(s,7,25,41,77.5,3);rect(s,16,32.5,32,72.45,.65);
 ext("End supports and clear opening",s,"CarrierFloor",solid);
 s=xy("Two local lands under keeper toes");
 rect(s,15.2,37.2,18.32,40.65,.45);rect(s,29.68,37.2,32.8,40.65,.45);
 ext("Board edge bearings",s,"CarrierFloor",join);
 s=xy("45 x 16 seat",2);rect(s,7,25,41,77.5,3);rect(s,16,29.5,32,74.5,.8);
 ext("Locate module perimeter",s,"Fence",join);
 s=xy("Connector relief",3.6);rect(s,17.4,24,30.6,30.3,.5);
 ext("Open port toward bottom",s,"Fence",cut,false);
 s=xy("Edge access clear of board components",3.6);
 rect(s,10.45,41.65,18.6,57.9,2.25);
 rect(s,29.4,41.65,37.55,57.9,2.25);
 ext("Two service recesses",s,"4 mm",cut,false);
 s=pattern("Alignment pockets below keeper",3.6,XSen,YSen,2.6,"RegisterPocket");
 ext("Four locating recesses",s,"PocketDepth",cut,false);
 s=pattern("26 x 30 pattern",0,XSen,YSen,1.3,"KeeperClearance");
 ext("Clear for M2 screws",s,"5 mm",cut);
 closepart("Radar-tray","V5 | End-supported 45 x 16 seat, connector down. Match four keeper collars to the recesses.");
}
static void keeper(double gap=1.2,string name="Radar-keeper"){
 beginpart(131,204,193,"mist");
 param("GripHeight",2.4,"Broad flat face on bed, stepped contacts up.");
 param("PCBThickness",gap,"Actual bare PCB thickness. Fit only one keeper.");
 param("KeeperClearance",2.6,"Unthreaded clearance for four nylon M2 screws.");
 param("CollarDiameter",4.8,"Fit to the 5.2 mm pockets in the tray.");
 param("CollarHeight",.8,"Keep the flat rim seated even with shallow pocket variation.");
 var s=xy("Single bridge");rect(s,7.55,33.1,40.45,76.9,2.15);
 ext("Retaining plate",s,"GripHeight",solid);
 s=xy("No contact over test pads or ICs");rect(s,15.25,31,32.75,72.6,1.2);
 ext("Clear central components",s,"3 mm",cut);
 s=xy("Short side stops");
 rect(s,14,37.8,17.8,39,.26);rect(s,30.2,37.8,34,39,.26);
 ext("Stops over the two lands",s,"GripHeight",join);
 if(gap<1.59){
 s=xy("Three contact regions");
 rect(s,16.42,37.8,17.8,39,.26);rect(s,30.2,37.8,31.58,39,.26);
 rect(s,19.8,72.72,28.2,74.01,.3);
 ext("Match measured thickness",s,"1.6 mm - PCBThickness",join,false);
 }
 s=pattern("Four coaxial locators",0,XSen,YSen,2.4,"CollarDiameter");
 ext("Locate to the tray pockets",s,"CollarHeight",join,false);
 s=pattern("Retainer pattern",2.4,XSen,YSen,1.3,"KeeperClearance");
 ext("Through bores",s,"4 mm",cut,false);
 closepart(name,"V5 | Ring-registered keeper. Check three bare contact zones against the real radar.");
}
static void sled(){
 beginpart(28,133,129,"mineral");
 param("Web",2.4,"Nominal penetration of M2 x 4 into purchased unit is 1.6 mm. Check the insert.");
 param("InsertClearance",2.6,"Unthreaded clearance for attachment screws.");
 var s=xy("42 x 56.5 sled");rect(s,70,21,112,77.5,4);
 ext("Controller floor",s,"Web",solid);
 s=pattern("Plate mounting pattern",0,XCpu,YCpu,1.3);
 ext("Clearance to chassis",s,"3 mm",cut);
 s=pattern("16 mm centers at 9.4 from port",0,new double[]{83,99},new double[]{35.4},1.3,"InsertClearance");
 ext("M2 from below",s,"3 mm",cut);
 s=xy("Rear stop",2.4);rect(s,82,74.8,100,77.05,.9);
 ext("Keep controller aligned",s,"2.4 mm",join);
 s=xy("Outer edge guides",2.4);
 foreach(double x in new[]{76.35,103.65})foreach(double y in new[]{30.25,65.75})rect(s,x,y,x+2,y+4,.65);
 ext("Four low guides clear buttons",s,"2 mm",join);
 s=xy("Cable relief");rect(s,83.25,20,98.75,25.5,1.5);
 ext("Open below HY2",s,"3 mm",cut);
 closepart("Compute-sled","V5 | Removable StickC-Plus2 seat, USB-C down. Mount controller first.");
}
}
