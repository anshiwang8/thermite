using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO;
public partial class Run{
static ComponentOccurrence occ(string name){return cd.Occurrences.Cast<ComponentOccurrence>().First(o=>o.Name==name);}
static ComponentOccurrence add(string file,string name,double x,double y,double z,string mult,bool reverse=false){
 var m=tg.CreateMatrix(); if(reverse)m.SetToRotation(Math.PI,tg.CreateVector(0,0,1),tg.CreatePoint(0,0,0));m.SetTranslation(tg.CreateVector(x/10,y/10,z/10));
 var comp=cd.Occurrences.Add(path+file+".ipt",m);comp.Name=name;comp.Grounded=false;
 string[] disp={x+" mm",y+" mm",z+" mm + "+mult+" ul * Explode"};
 for(int j=1;j<=3;j++){
 var pl=plane(comp,j);
 if(j<3&&reverse){var c=cd.Constraints.AddMateConstraint(cd.WorkPlanes[j],pl,disp[j-1]);c.Name=name+" - "+"XYZ"[j-1];}
 else{var c=cd.Constraints.AddFlushConstraint(cd.WorkPlanes[j],pl,disp[j-1]);c.Name=name+" - "+"XYZ"[j-1];}
 }
 return comp;
}
static void fit(){
 reps[1].Activate();
 foreach(string name in new[]{"Indicator","R1","R2","Board"})occ(name).Delete();
 foreach(AssemblyConstraint c in cd.Constraints){
 if(c.Name.StartsWith("Screw")){
 var par=((FlushConstraint)c).Offset;
 if(c.Name.EndsWith("X"))par.Expression=(double)par.Value<3?"15 mm":"45 mm";
 if(c.Name.EndsWith("Y"))par.Expression=(double)par.Value<2?"9 mm":"33 mm";
 if(c.Name.EndsWith("Z"))par.Expression="10.71 mm + 1.65 ul * Explode";
 }}
 add("Rd-03D-V2","Sensor",27.5,21,3.8,"0.34");
 add("Keeper","Lower retainer",30,9,5.2,"0.65");
 add("Keeper","Upper retainer",30,33,5.2,"0.65",true);
 add("KiCad-carrier","Carrier",30,21,9.2,"1");
 add("Wiring","Cables",0,0,0,"1");
 asm.PropertySets["Design Tracking Properties"]["Part Number"].Value="Thermite V3";
 asm.PropertySets["Design Tracking Properties"]["Description"].Value="Rd-03D V2 and KiCad Rev 3A | hand-press enclosure";
}
static void configure(){
 var names=new[]{"Default","01 Closed","02 Inside","03 Case only","04 Plate only","05 Wall side","06 Pin seats","07 Sensor cradle","08 Electronics","09 Antenna","10 Carrier","11 Wireless lid","12 Printed parts"};
 foreach(string n in names){
 DesignViewRepresentation v;try{v=reps[n];}catch{v=reps.Add(n);}
 v.Activate();v.AutoSaveCamera=false;var show=a.TransientObjects.CreateObjectCollection();var hide=a.TransientObjects.CreateObjectCollection();
 foreach(ComponentOccurrence o in cd.Occurrences){string nm=o.Name;
 bool wall=nm=="Dock"||nm.StartsWith("Tack");
 bool mech=wall||nm=="Base"||nm=="Lid"||nm.StartsWith("Screw")||nm.StartsWith("Bolt");
 bool vis=n=="11 Wireless lid"?nm=="Lid"||nm=="Radio"||nm.StartsWith("Bolt"):n=="12 Printed parts"?nm=="Lid"||nm=="Base"||nm=="Dock"||nm.Contains("retainer"):n=="02 Inside"?nm!="Lid"&&nm!="Radio"&&!nm.StartsWith("Bolt"):n=="03 Case only"?!wall:n=="04 Plate only"?nm=="Dock":n=="06 Pin seats"?wall:n=="07 Sensor cradle"?nm=="Base"||nm=="Sensor"||nm.Contains("retainer"):n=="08 Electronics"||n=="09 Antenna"?!mech&&!nm.Contains("retainer"):n=="10 Carrier"?nm=="Carrier":true;
 if(vis)show.Add(o);else hide.Add(o);}
 if(hide.Count>0)v.SetVisibilityOfOccurrences(hide,false);v.SetVisibilityOfOccurrences(show,true);
 var cam=v.Camera;bool rear=n=="05 Wall side"||n=="09 Antenna";bool sub=n=="08 Electronics"||n=="09 Antenna"||n=="10 Carrier";
 cam.Target=tg.CreatePoint(3,2.1,1.32);cam.Eye=tg.CreatePoint(3+(rear?-4:3),2.1-(n=="02 Inside"||n=="07 Sensor cradle"?4:8),rear?-14:n=="02 Inside"||n=="07 Sensor cradle"?20:15);
 cam.UpVector=tg.CreateUnitVector(0,1,0);cam.SetExtents(sub?8.7:10.8,sub?7:9);v.Camera=cam;
 P(n+" : "+show.Count);
 }
 reps["01 Closed"].Activate();
}
}
