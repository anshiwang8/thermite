using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO;
public partial class Run{
static Application a; static AssemblyDocument asm; static AssemblyComponentDefinition cd;static TransientGeometry tg;static DesignViewRepresentations reps;
static void start(Application app){
 a=app;tg=app.TransientGeometry;
 asm=(AssemblyDocument)a.Documents.ItemByName[path+"Thermite-V5.iam"];cd=asm.ComponentDefinition;reps=cd.RepresentationsManager.DesignViewRepresentations;
}
static object plane(ComponentOccurrence o,int id){object x; o.CreateGeometryProxy(((PartComponentDefinition)o.Definition).WorkPlanes[id],out x);return x;}
static void pins(){
 reps[1].Activate();var dock=cd.Occurrences[11];
 var param=cd.Parameters.UserParameters.AddByExpression("PinFloat","0 mm",UnitsTypeEnum.kMillimeterLengthUnits);param.Comment="0 mm = pins against base during press. -0.2 mm = heads resting on pocket floors.";
 int j=0;
 foreach(double y in new double[]{35,7})foreach(double x in new double[]{7,53}){
 var m=tg.CreateMatrix();m.SetTranslation(tg.CreateVector(x/10,y/10,0));var o=cd.Occurrences.Add(path+"Thumbtack.ipt",m);o.Name="Tack "+(++j);o.Grounded=false;
 string[] offs={x+" mm",y+" mm","PinFloat + 0.75 ul * Explode"};
 for(int axis=1;axis<=3;axis++){
 var fc=cd.Constraints.AddFlushConstraint(plane(dock,axis),plane(o,axis),offs[axis-1]);fc.Name=o.Name+" - "+"XYZ"[axis-1];}
 }
 asm.PropertySets["Design Tracking Properties"]["Part Number"].Value="Thermite";
 asm.PropertySets["Design Tracking Properties"]["Description"].Value="Thermite | Hand-press drywall prototype, four captive tacks and two release arms";
}
static void check(string title,bool details=false){
 P(title+"   updated "+asm.Update2(false)+" "+B(cd.PreciseRangeBox));
 int bad=0;foreach(AssemblyConstraint cons in cd.Constraints)if(cons.HealthStatus!=HealthStatusEnum.kUpToDateHealth){bad++;P("ERROR "+cons.Name+" "+cons.HealthStatus);}
 var objs=a.TransientObjects.CreateObjectCollection();
 foreach(ComponentOccurrence o in cd.Occurrences){if(details)P(o.Name+" "+B(o.PreciseRangeBox)+" "+o.Visible+" "+o.Appearance.DisplayName);objs.Add(o);}
 var r=cd.AnalyzeInterference(objs);
 P("constraints "+cd.Constraints.Count+" bad "+bad+"    interference count "+r.Count);
 foreach(InterferenceResult ir in r)P(ir.OccurrenceOne.Name+" - "+ir.OccurrenceTwo.Name+" overlap mm^3 "+ir.Volume*1000);
}
static void setPar(string name,double val){cd.Parameters.UserParameters[name].Expression=val+" mm";if(!asm.Update2(false))throw new Exception("update failed "+name);}
static void views(){
 if(reps.Count==6)reps.Add("05 Wall side");
 if(reps.Count==7)reps.Add("06 Pin seats");
 string[] names={"Default","01 Closed","02 Inside","03 Case only","04 Plate only","05 Wall side","06 Pin seats"};
 foreach(string nm in names){
 var v=reps[nm];v.Activate();v.AutoSaveCamera=false;var show=a.TransientObjects.CreateObjectCollection();var hide=a.TransientObjects.CreateObjectCollection();
 int i=0;
 foreach(ComponentOccurrence o in cd.Occurrences){i++;bool vis=nm=="02 Inside"?i!=2:nm=="03 Case only"?i<11:nm=="04 Plate only"?i==11:nm=="06 Pin seats"?i>=11:true;
 if(vis)show.Add(o);else hide.Add(o);}
 if(hide.Count!=0)v.SetVisibilityOfOccurrences(hide,false);if(show.Count!=0)v.SetVisibilityOfOccurrences(show,true);
 var c=v.Camera;bool rear=nm=="05 Wall side";bool plate=nm=="04 Plate only"||nm=="06 Pin seats";var y=rear?-11.5:-6.5;
 c.Target=tg.CreatePoint(3,2.1,plate?.05:.7);c.Eye=tg.CreatePoint(3+(rear?-8:6),2.1+y,rear?-12:plate?18:15);c.UpVector=tg.CreateUnitVector(0,1,0);c.SetExtents(10.5,9.0);v.Camera=c;
 var actual=v.Camera;P(nm+" "+Pt(actual.Eye)+" to "+Pt(actual.Target)+" vis "+String.Join(",",cd.Occurrences.Cast<ComponentOccurrence>().Where(o=>o.Visible).Select(o=>o.Name)));
 }
 reps["01 Closed"].Activate();
}
}



