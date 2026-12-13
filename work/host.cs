using System;
using System.IO;
using System.Threading;
using Microsoft.CSharp;
using System.CodeDom.Compiler;
using System.Reflection;
using System.Runtime.InteropServices;
using Inventor;
class Host {
 [STAThread] static void Main() {
 Application a=null;
 try{
 a=(Application)Activator.CreateInstance(Type.GetTypeFromProgID("Inventor.Application"));
 Console.WriteLine("Ready "+a.MainFrameHWND+" "+a.Visible+" docs "+a.Documents.Count);
 if (a.Visible || a.Documents.Count>0) { a=null;return; }
 a.SilentOperation=true;
 a.UserInterfaceManager.UserInteractionDisabled=true;
 System.IO.File.WriteAllText("ready","ready");
 DateTime last=DateTime.Now;
 while((DateTime.Now-last).TotalMinutes<35){
 if(!System.IO.File.Exists("command")){Thread.Sleep(150);continue;}
 string line=System.IO.File.ReadAllText("command").Trim();
 System.IO.File.Delete("command");
 if(line=="exit")break;
 last=DateTime.Now;
 try{
 using (var sw=new StreamWriter("log",false,new System.Text.UTF8Encoding(false))){
 var writer=Console.Out;
 sw.AutoFlush=true;
 Console.SetOut(sw);
 try{
 var settings=new CompilerParameters(new string[]{"System.dll","System.Core.dll","Microsoft.CSharp.dll","Autodesk.Inventor.Interop.dll"});
 settings.GenerateInMemory=true;
 settings.IncludeDebugInformation=true;
 var result=new CSharpCodeProvider().CompileAssemblyFromFile(settings,line.Split('|'));
 foreach(CompilerError err in result.Errors)Console.WriteLine(err);
 if(!result.Errors.HasErrors)result.CompiledAssembly.GetType("Run").GetMethod("Go").Invoke(null,new object[]{a});
 }catch(Exception ex){Console.WriteLine(ex);}
 finally{Console.SetOut(writer);}
 }
 }finally{System.IO.File.WriteAllText("done",line);}
 }
 }catch(Exception ex){Console.WriteLine(ex);}
 finally{if(a!=null){try{a.Documents.CloseAll(false);a.UserInterfaceManager.UserInteractionDisabled=false;a.SilentOperation=false;a.Quit();}catch(Exception e){Console.WriteLine(e);} }}
 }
}
