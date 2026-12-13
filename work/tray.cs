using Inventor; using System; using System.Linq; using System.Collections.Generic; using IO=System.IO; public partial class Run { static void P(object x){Console.WriteLine(x);} static string Pt(Point p){return String.Format("({0:F3},{1:F3},{2:F3})",10*p.X,10*p.Y,10*p.Z);} static string B(Box b){return Pt(b.MinPoint)+" - "+Pt(b.MaxPoint);} static string src=@"C:\Users\anshi\Desktop\thermite\cad\v1\";static string path=IO.Path.GetFullPath(@"..\outputs\Thermite-Drywall\")+"".Trim();  public static void Go(Application app){
start(app);
var m=tg.CreateMatrix();m.SetTranslation(tg.CreateVector(0,0,-1.34));var tr=cd.Occurrences.Add(path+"Loading-tray.ipt",m);tr.Grounded=true;
try{check("Bench",true);setPar("PinFloat",-.2);check("Bench with loose pins");P("tray "+B(tr.PreciseRangeBox));}finally{setPar("PinFloat",0);tr.Delete();}
foreach(ApplicationAddIn ad in app.ApplicationAddIns)if(ad.DisplayName.ToUpper().Contains("STEP")||ad.DisplayName.ToUpper().Contains("STL")){
 P(ad.DisplayName+" "+ad.ClassIdString);
 TranslatorAddIn tx=(TranslatorAddIn)ad;
 var ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=IOMechanismEnum.kFileBrowseIOMechanism;
 var opt=app.TransientObjects.CreateNameValueMap();
 if(tx.HasSaveCopyAsOptions[asm,ctx,opt])for(int i=1;i<=opt.Count;i++)P(opt.Name[i]+" "+opt.Value[opt.Name[i]]);
}
} }
