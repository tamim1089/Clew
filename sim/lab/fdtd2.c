/* Two-dimensional full field solver, leapfrog, CPML edges. mode 0: field along the third axis is E (E parallel to edges); mode 1: it is H.
   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC fdtd2.c -o fdtd2.so */
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define I(i,j) ((long)(i)*ny+(j))
void run(int mode,int nx,int ny,int nt,double h,double dt,const float*eps,const float*sig,int np,int sx,int sy,const float*src,int nr,const int*rx,const int*ry,float*rec){
 const double e0=8.8541878128e-12,m0=1.25663706212e-6,c=299792458.0; long N=(long)nx*ny; float*F=calloc(N,4),*A=calloc(N,4),*B=calloc(N,4),*pA=calloc(N,4),*pB=calloc(N,4),*p1=calloc(N,4),*p2=calloc(N,4),*c1=malloc(N*4),*c2=malloc(N*4),*d1=malloc(N*4),*d2=malloc(N*4);
 int n=nx>ny?nx:ny; float*bx[2],*ax[2],*by[2],*ay[2];
 for(int s=0;s<2;s++){bx[s]=calloc(n,4);ax[s]=calloc(n,4);by[s]=calloc(n,4);ay[s]=calloc(n,4);
  for(int k=0;k<2;k++){int m=k?ny:nx;for(int i=0;i<m;i++){double x=i+0.5*s,q=0;if(x<np)q=(np-x)/np;else if(x>m-1-np)q=(x-(m-1-np))/np;double sm=0.8*4/(377.0*h)/1.5,sg=sm*q*q*q,al=0.05*(1-q),b=exp(-(sg+al)*dt/e0),a=sg>0?sg/(sg+al)*(b-1):0;(k?by:bx)[s][i]=b;(k?ay:ax)[s][i]=a;}}}
 /* c1,c2: coefficients of E at F points (mode 0) or at A points (mode 1); d1,d2 at B points */
 for(int i=0;i<nx;i++)for(int j=0;j<ny;j++){long k=I(i,j);double e,s;
  if(mode==0){e=eps[k];s=sig[k];}else{int q=j>0?j:0;/* A=Ex at (i,j-1/2) */long l=I(i,q>0?q-1:0);e=.5*(eps[k]+eps[l]);s=.5*(sig[k]+sig[l]);}
  c1[k]=(1-s*dt/(2*e0*e))/(1+s*dt/(2*e0*e));c2[k]=dt/(e0*e)/(1+s*dt/(2*e0*e))/h;
  if(mode==1){long l=I(i>0?i-1:0,j);e=.5*(eps[k]+eps[l]);s=.5*(sig[k]+sig[l]);d1[k]=(1-s*dt/(2*e0*e))/(1+s*dt/(2*e0*e));d2[k]=dt/(e0*e)/(1+s*dt/(2*e0*e))/h;}}
 float mh=dt/m0/h;
 /* A(i,j) sits at (i,j-1/2), B(i,j) at (i-1/2,j) */
 for(int t=0;t<nt;t++){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<nx;i++)for(int j=1;j<ny;j++){long k=I(i,j);float d=F[k]-F[k-1];if(j<=np||j>=ny-np-1){pA[k]=by[1][j-1]*pA[k]+ay[1][j-1]*d;d+=pA[k];}if(mode==0)A[k]-=mh*d;else A[k]=c1[k]*A[k]+c2[k]*d;}
  #pragma omp parallel for schedule(static)
  for(int i=1;i<nx;i++){int e=i<=np||i>=nx-np-1;for(int j=0;j<ny;j++){long k=I(i,j);float d=F[k]-F[k-ny];if(e){pB[k]=bx[1][i-1]*pB[k]+ax[1][i-1]*d;d+=pB[k];}if(mode==0)B[k]+=mh*d;else B[k]=d1[k]*B[k]-d2[k]*d;}}
  #pragma omp parallel for schedule(static)
  for(int i=1;i<nx-1;i++){int e=i<=np||i>=nx-np-1;for(int j=1;j<ny-1;j++){long k=I(i,j);float dx=B[k+ny]-B[k],dy=A[k+1]-A[k];if(e){p1[k]=bx[0][i]*p1[k]+ax[0][i]*dx;dx+=p1[k];}if(j<=np||j>=ny-np-1){p2[k]=by[0][j]*p2[k]+ay[0][j]*dy;dy+=p2[k];}
   if(mode==0)F[k]=c1[k]*F[k]+c2[k]*(dx-dy);else F[k]+=mh*(dy-dx);}}
  F[I(sx,sy)]+=src[t];for(int r=0;r<nr;r++)rec[(long)r*nt+t]=F[I(rx[r],ry[r])];}
 float*z[]={F,A,B,pA,pB,p1,p2,c1,c2,d1,d2};for(int i=0;i<11;i++)free(z[i]);for(int s=0;s<2;s++){free(bx[s]);free(ax[s]);free(by[s]);free(ay[s]);}}
