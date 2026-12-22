/* one 2D run, vertical field; compiled by claude_p2_fdtd.py */
#include <math.h>
#include <xmmintrin.h>
void run(int nx, int ny, int n, float *E, float *Hx, float *Hy, const float *ca, const float *cb, const float *da, const float *db, int s, const float *src, int m, const int *rec, float *out){
  _mm_setcsr(_mm_getcsr()|0x8040); /* tiny numbers count as zero, otherwise several times slower */
  for(int k=0;k<n;k++){
    for(int i=0;i<nx-1;i++){ float *e=E+i*(long)ny,*hx=Hx+i*(long)ny,*hy=Hy+i*(long)ny; const float *a=da+i*(long)ny,*b=db+i*(long)ny;
      for(int j=0;j<ny-1;j++){ hx[j]=a[j]*hx[j]-b[j]*(e[j+1]-e[j]); hy[j]=a[j]*hy[j]+b[j]*(e[j+ny]-e[j]); } }
    for(int i=1;i<nx-1;i++){ float *e=E+i*(long)ny,*hx=Hx+i*(long)ny,*hy=Hy+i*(long)ny; const float *a=ca+i*(long)ny,*b=cb+i*(long)ny;
      for(int j=1;j<ny-1;j++) e[j]=a[j]*e[j]+b[j]*(hy[j]-hy[j-ny]-hx[j]+hx[j-1]); }
    E[s]+=src[k]; for(int q=0;q<m;q++) out[k*(long)m+q]=E[rec[q]];
  } }
