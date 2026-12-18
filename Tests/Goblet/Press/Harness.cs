using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Linq;
using System.Collections.Generic;
using C=System.Drawing.Color;
using R=System.Drawing.RectangleF;

// A file-only mock of IMGUI. Reads the shipping C# hit areas and UVs directly.
// No operating-system events, desktop capture, window or game process is used.
namespace UnityEngine {
    public sealed class TextAsset {
        public byte[] bytes;
        public static implicit operator bool(TextAsset text)=>text!=null;
    }
    public enum EventType {Repaint}
    public static class Event {public class Item{public EventType type=EventType.Repaint;} public static Item current=new();}
    public static class Screen {public static int width,height;}
    public static class Application {public static bool isFocused=true,isBatchMode=false;}
    public static class Time {public static float unscaledTime;}
    public sealed class Texture2D {
        public static Texture2D whiteTexture=new();
        public Bitmap bitmap;
        public int width=>bitmap.Width;
        public int height=>bitmap.Height;
        public static implicit operator bool(Texture2D t)=>t!=null;
    }
    public static class Resources {
        static readonly Dictionary<string,object> cache=new();
        public static T Load<T>(string id){
            const string folder="Assets/Resources/";
            if(!cache.TryGetValue(id,out var v)){
                v=typeof(T)==typeof(TextAsset)?(object)new TextAsset{bytes=File.ReadAllBytes(folder+id+".bytes")}:
                    new Texture2D{bitmap=new Bitmap(folder+id+".png")};
                cache.Add(id,v);
            }
            return (T)v;
        }
    }
    public static class Input {
        public static Vector2 mousePosition,mouseScrollDelta;
        public static KeyCode key;
        public static int click=-1;
        public static bool GetKeyDown(KeyCode k)=>key==k;
        public static bool GetKey(KeyCode k)=>key==k;
        public static bool GetMouseButtonDown(int n)=>click==n;
    }
    public static class GUIUtility {
        public static void RotateAroundPivot(float degrees,Vector2 center){
            GUI.output.TranslateTransform(center.x,center.y);
            GUI.output.RotateTransform(degrees);
            GUI.output.TranslateTransform(-center.x,-center.y);
        }
    }
    public static class GUI {
        public static Matrix matrix{get=>output.Transform;set=>output.Transform=value;}
        public static System.Drawing.Graphics output;
        public static Color color=Color.white;
        static R Box(Rect r)=>new R(r.x,r.y,r.width,r.height);
        public static void DrawTexture(Rect target,Texture2D tex){
            if(tex==Texture2D.whiteTexture){
                using var veil=new SolidBrush(C.FromArgb((int)(color.a*255),(int)(color.r*255),(int)(color.g*255),(int)(color.b*255)));
                output.FillRectangle(veil,Box(target));
            }else DrawTextureWithTexCoords(target,tex,new Rect(0,0,1,1));
        }
        public static void DrawTextureWithTexCoords(Rect t,Texture2D tex,Rect uv){
            int w=tex.width,h=tex.height;
            if(t.x< -1||t.y< -1||t.xMax>Screen.width+1||t.yMax>Screen.height+1)
                throw new InvalidDataException("Outside viewport "+t);
            output.DrawImage(tex.bitmap,Box(t),new R(uv.x*w,(1-uv.yMax)*h,uv.width*w,uv.height*h),GraphicsUnit.Pixel);
        }
    }
}

