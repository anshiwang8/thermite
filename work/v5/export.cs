using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO;
public partial class Run{
static void export(Document d,string file,bool step=false){
 var tx=(TranslatorAddIn)a.ApplicationAddIns.ItemById[step?"{90AF7F40-0C01-11D5-8E83-0010B541CD80}":"{533E9A98-FC3B-11D4-8E7E-0010B541CD80}"];if(!tx.Activated)tx.Activate();
 var ctx=a.TransientObjects.CreateTranslationContext();ctx.Type=IOMechanismEnum.kFileBrowseIOMechanism;
 var opt=a.TransientObjects.CreateNameValueMap();
 if(tx.HasSaveCopyAsOptions[d,ctx,opt]){
 if(step){
 opt.Value["ApplicationProtocolType"]=3;opt.Value["IncludeSketches"]=false;opt.Value["ExportUCS"]=false;opt.Value["Description"]="Thermite V5 | radar interface prototype";
 }else{
 opt.Value["Resolution"]=0;opt.Value["ExportUnits"]=5;opt.Value["OutputFileType"]=0;opt.Value["ExportColor"]=false;}
 }
 var dat=a.TransientObjects.CreateDataMedium();dat.FileName=file;tx.SaveCopyAs(d,ctx,opt,dat);P("saved "+file);
}
static void mesh(){
 var names=new HashSet<string>();
 foreach(ComponentOccurrence o in cd.Occurrences){
 var dd=(PartDocument)o.Definition.Document;string id=IO.Path.GetFileNameWithoutExtension(dd.FullFileName);var m=o.Transformation;P(o.Name+" "+id+" "+m.Cell[1,4]*10+" "+m.Cell[2,4]*10+" "+m.Cell[3,4]*10+" "+m.Cell[1,1]+" "+m.Cell[2,2]+" "+m.Cell[3,3]);
 if(names.Add(id)){P(id+" exact volume "+dd.ComponentDefinition.MassProperties.Volume*1000);export((Document)dd,IO.Path.GetFullPath(@"mesh\"+id+".stl"));}
 }
 var tray=(PartDocument)a.Documents.Open(path+"Loading-tray.ipt",false);
 P("Tray exact volume "+tray.ComponentDefinition.MassProperties.Volume*1000);
 export((Document)tray,IO.Path.GetFullPath(@"mesh\Loading-tray.stl"));tray.Close(true);
}
}



