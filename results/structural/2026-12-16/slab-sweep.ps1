param([double]$d)
$ErrorActionPreference="Stop"
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Diagnostics;
public class SlabSweep {
[DllImport("nvcuda")] static extern int cuInit(uint f);
[DllImport("nvcuda")] static extern int cuDevicePrimaryCtxRetain(out IntPtr c,int dev);
[DllImport("nvcuda")] static extern int cuCtxSetCurrent(IntPtr c);
[DllImport("nvcuda",CharSet=CharSet.Ansi)] static extern int cuModuleLoadData(out IntPtr m,string src);
[DllImport("nvcuda",CharSet=CharSet.Ansi)] static extern int cuModuleGetFunction(out IntPtr f,IntPtr m,string name);
[DllImport("nvcuda")] static extern int cuMemAlloc_v2(out ulong p,UIntPtr bytes);
[DllImport("nvcuda")] static extern int cuLaunchKernel(IntPtr f,uint gx,uint gy,uint gz,uint bx,uint by,uint bz,uint sm,IntPtr s,IntPtr[] args,IntPtr extra);
[DllImport("nvcuda")] static extern int cuMemcpyDtoH_v2([Out] double[] a,ulong p,UIntPtr n);
static void Check(int err){if(err!=0)throw new Exception("CUDA "+err);}
public static double[] Run(double d){
const int n=1048576;
string ptx=@".version 6.0
.target sm_52
.address_size 64
.visible .entry sweep(.param .u64 ptr,.param .f64 thickness){
.reg .b32 i,b,t;
.reg .b64 p,ofs;
.reg .f64 e,x,y,d;
mov.u32 b,%ctaid.x;
mov.u32 t,%tid.x;
mad.lo.u32 i,b,256,t;
cvt.rn.f64.u32 e,i;
mul.rn.f64 e,e,0d3ED0000000000000;
add.rn.f64 e,e,0d4000000000000000;
sqrt.rn.f64 x,e;
sub.rn.f64 x,x,0d3FF0000000000000;
ld.param.f64 d,[thickness];
mul.rn.f64 y,x,d;
ld.param.u64 p,[ptr];
mul.wide.u32 ofs,i,8;
add.u64 p,p,ofs;
st.global.f64 [p],y;
ret;
}";
Check(cuInit(0)); IntPtr c,m,f; Check(cuDevicePrimaryCtxRetain(out c,0));Check(cuCtxSetCurrent(c));Check(cuModuleLoadData(out m,ptx));Check(cuModuleGetFunction(out f,m,"sweep"));
ulong ptr; UIntPtr bytes=(UIntPtr)(n*8);Check(cuMemAlloc_v2(out ptr,bytes));
IntPtr a=Marshal.AllocHGlobal(8), b2=Marshal.AllocHGlobal(8);
Marshal.WriteInt64(a,(long)ptr);Marshal.WriteInt64(b2,BitConverter.DoubleToInt64Bits(d));
var vals=new double[n];var timer=Stopwatch.StartNew();
Check(cuLaunchKernel(f,n/256,1,1,256,1,1,0,IntPtr.Zero,new IntPtr[]{a,b2},IntPtr.Zero));Check(cuMemcpyDtoH_v2(vals,ptr,bytes));timer.Stop();
double err=0; for(int i=0;i<n;i++){double refv=d*(Math.Sqrt(2.0+i/262144.0)-1);err=Math.Max(err,Math.Abs(refv-vals[i]));}
return new double[]{vals[0],vals[n-1],err,timer.Elapsed.TotalMilliseconds};
}}
'@
$r=[SlabSweep]::Run($d)
[ordered]@{hostname=$env:COMPUTERNAME;thickness_m=$d;cases=1048576;min_excess_path_m=$r[0];max_excess_path_m=$r[1];max_cpu_gpu_difference_m=$r[2];launch_and_readback_ms=$r[3]} | ConvertTo-Json
