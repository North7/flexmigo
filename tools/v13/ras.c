#include <math.h>
#include <stdlib.h>
// orthographic z-buffer: P in view space (x,y pixels, z toward the viewer is larger); out = triangle index or -1
void ras(const float*P,const int*T,int nt,int w,int h,float*Z,int*O){for(int i=0;i<w*h;i++){Z[i]=-1e9f;O[i]=-1;}
 for(int t=0;t<nt;t++){const float*a=P+3*T[3*t],*b=P+3*T[3*t+1],*c=P+3*T[3*t+2];float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  int X0=(int)ceilf(x0),X1=(int)floorf(x1),Y0=(int)ceilf(y0),Y1=(int)floorf(y1);if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>=w)X1=w-1;if(Y1>=h)Y1=h-1;if(X0>X1||Y0>Y1)continue;
  float d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);if(fabsf(d)<1e-9f)continue;d=1/d;
  for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){float u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))*d,v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))*d;if(u<-1e-5f||v<-1e-5f||u+v>1.00001f)continue;float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);int k=y*w+x;if(z>Z[k]){Z[k]=z;O[k]=t;}}}}
