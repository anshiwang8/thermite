using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO;
public partial class Run{
static ComponentOccurrence occ(string name){return cd.Occurrences.Cast<ComponentOccurrence>().First(o=>o.Name==name);}
static ComponentOccurrence add(string file,string name,double x,double y,double z,string mult,bool reverse=false){
 var m=tg.CreateMatrix(); if(reverse)m.SetToRotation(Math.PI,tg.CreateVector(0,0,1),tg.CreatePoint(0,0,0));m.SetTranslation(tg.CreateVector(x/10,y/10,z/10));
 var comp=cd.Occurrences.Add(path+file+".ipt",m);comp.Name=name;comp.Grounded=false;
 string[] disp={x+" mm",y+" mm",z+" mm + ("+mult+" ul) * Explode"+(file=="Thumbtack"?" + PinFloat":"")};
 for(int j=1;j<=3;j++){
 var pl=plane(comp,j);
 if(j<3&&reverse){var c=cd.Constraints.AddMateConstraint(cd.WorkPlanes[j],pl,disp[j-1]);c.Name=name+" - "+"XYZ"[j-1];}
 else{var c=cd.Constraints.AddFlushConstraint(cd.WorkPlanes[j],pl,disp[j-1]);c.Name=name+" - "+"XYZ"[j-1];}
 }
 return comp;
}

static void design(){
 a=app0;tg=a.TransientGeometry;
 asm=(AssemblyDocument)a.Documents.Add(DocumentTypeEnum.kAssemblyDocumentObject,"",false);
 asm.UnitsOfMeasure.LengthUnits=UnitsTypeEnum.kMillimeterLengthUnits;
 cd=asm.ComponentDefinition;reps=cd.RepresentationsManager.DesignViewRepresentations;
 var xo=cd.Parameters.UserParameters.AddByExpression("Explode","0 mm",UnitsTypeEnum.kMillimeterLengthUnits);
 xo.Comment="Use 14 mm for a separated view with the two harnesses hidden. Restore 0 mm before export.";
 var fl=cd.Parameters.UserParameters.AddByExpression("PinFloat","0 mm",UnitsTypeEnum.kMillimeterLengthUnits);
 fl.Comment="0 mm against the chassis. -0.2 mm when resting in the dock.";
 add("Chassis","Chassis",0,0,0,"0");
 add("Snap-dock","Dock",0,0,0,"-1.65");
 add("Faceplate","Faceplate",0,0,22.4,"3.15");
 int i=0;
 foreach(double y in YEdge)foreach(double x in XEdge){
 ++i;add("Thumbtack","Pin "+i,x,y,0,"-1.65");
 add("M3x8","Cover screw "+i,x,y,25.1,"3.88");
 }
 add("Radar-tray","Radar tray",0,0,5.4,"0.62");
 add("Radar","Radar",24,52,7.4,"1.15");
 add("Radar-keeper","Radar keeper",0,0,9,"1.65");
 i=0;foreach(double y in YSen)foreach(double x in XSen)add("Nylon-M2x10","Radar screw "+(++i),x,y,11.4,"2.43");
 add("Interface","Interface",55,50,5.4,"1.22");
 i=0;foreach(double y in YHub)foreach(double x in XHub)add("M2x5","Board screw "+(++i),x,y,6.91,"2.1");
 add("Compute-sled","Compute sled",0,0,5.4,"0.72");
 add("Compute","Compute",91,50,7.8,"1.6");
 add("M2x4","Compute bolt L",83,35.4,5.4,"0.40");
 add("M2x4","Compute bolt R",99,35.4,5.4,"0.40");
 i=0;foreach(double y in YCpu)foreach(double x in XCpu)add("M2x5","Sled screw "+(++i),x,y,7.8,"1.22");
 add("Grove","Controller lead",0,0,0,"1.22");
 add("Pigtail","Sensor lead",0,0,0,"1.22");
 asm.PropertySets["Design Tracking Properties"]["Part Number"].Value="Thermite V5";
 asm.PropertySets["Design Tracking Properties"]["Description"].Value="Rd-03D V2 | 5A carrier | M5Stack StickC-Plus2 | removable inserts";
 asm.PropertySets["Inventor Summary Information"]["Title"].Value="Thermite V5";
}
static Application app0;
static void perspectives(){
 string[] names={"01 Complete","02 Inside","03 Radar cassette","04 Controller sled","05 Electronics","06 Wall face","07 Dock","08 Printed parts","09 Explode ready","10 Harnesses","11 Interface","12 Service window"};
 foreach(string n in names){
 DesignViewRepresentation v;try{v=reps[n];}catch{v=reps.Add(n);}
 v.Activate();v.AutoSaveCamera=false;
 var show=a.TransientObjects.CreateObjectCollection();var hide=a.TransientObjects.CreateObjectCollection();
 foreach(ComponentOccurrence o in cd.Occurrences){
 string k=o.Name;bool front=k=="Faceplate"||k.StartsWith("Cover"),lead=k.Contains("lead"),pins=k=="Dock"||k.StartsWith("Pin"),rad=k.StartsWith("Radar"),comp=k.StartsWith("Compute")||k.StartsWith("Sled"),elec=k=="Compute"||k=="Radar"||k=="Interface";
 bool vis=n=="02 Inside"?!front:n=="03 Radar cassette"?rad:n=="04 Controller sled"?comp:n=="05 Electronics"?elec||lead:n=="06 Wall face"?elec:n=="07 Dock"?pins:n=="08 Printed parts"?(!elec&&!k.Contains("screw")&&!k.Contains("bolt")&&!lead&&!k.StartsWith("Pin")):n=="09 Explode ready"?!lead:n=="10 Harnesses"?lead||k=="Interface":n=="11 Interface"?k=="Interface":true;
 if(vis)show.Add(o);else hide.Add(o);}
 if(hide.Count>0)v.SetVisibilityOfOccurrences(hide,false);v.SetVisibilityOfOccurrences(show,true);
 var cam=v.Camera;bool rear=n=="06 Wall face"||n=="07 Dock";bool rs=n=="03 Radar cassette",cp=n=="04 Controller sled"||n=="12 Service window",pcb=n=="11 Interface",detail=rs||cp||pcb,ex=n=="09 Explode ready";
 double cx=rs?2.4:cp?9.1:pcb?5.5:5.9,cy=rs?5.2:cp?4.7:pcb?5:4.6,cz=ex?3.3:1.0;
 cam.Target=tg.CreatePoint(cx,cy,cz);cam.Eye=tg.CreatePoint(cx+(pcb?0:rear?-4:5),cy-(pcb?0:ex?22:n=="01 Complete"?12:6),cz+(rear?-24:ex?12:24));
 cam.UpVector=tg.CreateUnitVector(0,1,0);cam.SetExtents(detail?7.4:ex?19:15.8,detail?8.7:ex?18:13.2);v.Camera=cam;
 P(n+"   "+show.Count);
 }
 reps["01 Complete"].Activate();
}
}
