// cloth solver: small-step position based dynamics with physical units (kg, m, s, N)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef float f; typedef struct{f x,y,z;}V;
static inline V S(V a,V b){return(V){a.x-b.x,a.y-b.y,a.z-b.z};} static inline V A(V a,V b){return(V){a.x+b.x,a.y+b.y,a.z+b.z};} static inline V M(V a,f k){return(V){a.x*k,a.y*k,a.z*k};}
static inline f D(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V X(V a,V b){return(V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static inline f L(V a){return sqrtf(D(a,a));}
static void*rd(FILE*h,size_t n){void*p=malloc(n?n:1);if(fread(p,1,n,h)!=n){fprintf(stderr,"short read\n");exit(1);}return p;}
// spatial hash
typedef struct{int n,H;int*st,*it;f c;}G;
static inline unsigned hs(int x,int y,int z,int H){return((unsigned)(x*92837111)^(unsigned)(y*689287499)^(unsigned)(z*283923481))%(unsigned)H;}
static void gb(G*g,V*p,int n,f c){if(!g->st){g->H=2*n+1;g->st=malloc(4*(g->H+1));g->it=malloc(4*n);}g->n=n;g->c=c;memset(g->st,0,4*(g->H+1));
 for(int i=0;i<n;i++)g->st[hs(floorf(p[i].x/c),floorf(p[i].y/c),floorf(p[i].z/c),g->H)]++;for(int i=0;i<g->H;i++)g->st[i+1]+=g->st[i];for(int i=0;i<n;i++)g->it[--g->st[hs(floorf(p[i].x/c),floorf(p[i].y/c),floorf(p[i].z/c),g->H)]]=i;}
static V clos(V p,V a,V b,V c,f*u,f*v){V ab=S(b,a),ac=S(c,a),ap=S(p,a);f d1=D(ab,ap),d2=D(ac,ap);if(d1<=0&&d2<=0){*u=*v=0;return a;}V bp=S(p,b);f d3=D(ab,bp),d4=D(ac,bp);if(d3>=0&&d4<=d3){*u=1;*v=0;return b;}
 f vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){*u=d1/(d1-d3);*v=0;return A(a,M(ab,*u));}V cp=S(p,c);f d5=D(ab,cp),d6=D(ac,cp);if(d6>=0&&d5<=d6){*u=0;*v=1;return c;}f vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){*u=0;*v=d2/(d2-d6);return A(a,M(ac,*v));}
 f va=d3*d6-d5*d4;if(va<=0&&d4-d3>=0&&d5-d6>=0){f w=(d4-d3)/((d4-d3)+(d5-d6));*u=1-w;*v=w;return A(b,M(S(c,b),w));}f q=1/(va+vb+vc);*u=vb*q;*v=vc*q;return A(a,A(M(ab,*u),M(ac,*v)));}
static void nrm(V*p,int n,int*t,int nt,V*o){memset(o,0,n*sizeof(V));for(int i=0;i<nt;i++){int*q=t+3*i;V k=X(S(p[q[1]],p[q[0]]),S(p[q[2]],p[q[0]]));for(int j=0;j<3;j++)o[q[j]]=A(o[q[j]],k);}for(int i=0;i<n;i++)o[i]=M(o[i],1/(L(o[i])+1e-12f));}
static void inc(int n,int*t,int nt,int**st,int**it){int*s=calloc(n+1,4),*k=malloc(12*nt);for(int i=0;i<3*nt;i++)s[t[i]]++;for(int i=0;i<n;i++)s[i+1]+=s[i];for(int i=0;i<3*nt;i++)k[--s[t[i]]]=i/3;*st=s;*it=k;}
static f GR_=9.81f;
int main(int c,char**a){for(int i=3;i<c;i++)if(!strncmp(a[i],"grav=",5))GR_=atof(a[i]+5); // in out key=value
 f P[16]={24,.006f,.0022f,.35f,1.2f,.05f,.0045f,.15f,0,.0165f,.6f};const char*N[]={"sub","fps","skin","mu","drag","bdamp","self","selfmu","tether","rodr","rodx"};
 for(int i=3;i<c;i++)for(int k=0;k<11;k++){size_t l=strlen(N[k]);if(!strncmp(a[i],N[k],l)&&a[i][l]=='=')P[k]=atof(a[i]+l+1);}
 int SUB=P[0];f skin=P[2],mu=P[3],drag=P[4],bd=P[5],th=P[6],smu=P[7],teth=P[8];
 FILE*h=fopen(a[1],"rb");int*hd=rd(h,4*10);int n=hd[0],ne=hd[1],nb=hd[2],nt=hd[3],bn=hd[4],bt=hd[5],nf=hd[6],n0=hd[7],nt0=hd[8]; // first n0 verts / nt0 tris = shorts
 V*x=rd(h,12*n);f*w=rd(h,4*n);f*lab=rd(h,16*n);int*T=rd(h,12*nt);int*E=rd(h,8*ne);f*El=rd(h,4*ne),*Ec=rd(h,4*ne);int*B=rd(h,16*nb);f*Bk=rd(h,16*nb),*Bc=rd(h,4*nb);f*blab=rd(h,16*bn);int*BT=rd(h,12*bt);
 V*rest=malloc(12*n);memcpy(rest,x,12*n);long pos=ftell(h);V*b0=malloc(12*bn),*b1=malloc(12*bn),*bp=malloc(12*bn),*bo=malloc(12*bn),*n0_=malloc(12*bn),*pin0=malloc(12*n),*pin1=malloc(12*n);(void)pos;
 V*v=calloc(n,12),*p=malloc(12*n),*tn=malloc(12*n),*xs=malloc(12*n);int*bi,*bk,*ti,*tk;inc(bn,BT,bt,&bi,&bk);inc(n0>0?n0:1,T,nt0,&ti,&tk);
 int*ct=malloc(4*n),*cs=malloc(4*n);f*cu=malloc(8*n),*su=malloc(8*n);int cap=n*24,np=0;int*pr=malloc(8*cap);f*pd=malloc(4*cap);G gB={0},gS={0},gA={0};
 int nr=0;f*rod=0;for(int i=3;i<c;i++)if(!strncmp(a[i],"rod=",4)){FILE*q=fopen(a[i]+4,"rb");rod=malloc(8*(nf+2));nr=fread(rod,8,nf,q);fclose(q);} // a bar along x: y,z per frame
 FILE*o=fopen(a[2],"wb");f dt=1.f/60/SUB;fread(b1,12,bn,h);fread(pin1,12,n,h);fwrite(x,12,n,o);
 for(int fr=1;fr<nf;fr++){V*q=b0;b0=b1;b1=q;q=pin0;pin0=pin1;pin1=q;if(fread(b1,12,bn,h)!=(size_t)bn||fread(pin1,12,n,h)!=(size_t)n)break;
  for(int s=0;s<SUB;s++){f t=(s+1.f)/SUB,t0=(f)s/SUB;
   #define BP(i) A(M(b0[i],1-t),M(b1[i],t))
   #define BO(i) A(M(b0[i],1-t0),M(b1[i],t0))
   if(s%4==0){ // refresh contacts
    for(int i=0;i<bn;i++)bp[i]=BP(i);nrm(bp,bn,BT,bt,n0_);gb(&gB,bp,bn,.02f);f R=.036f;
    for(int i=0;i<n;i++){ct[i]=cs[i]=-1;if(w[i]==0)continue;f best=R*R;int bv=-1;V z=x[i];
     for(int X_=floorf((z.x-R)/.02f);X_<=floorf((z.x+R)/.02f);X_++)for(int Y=floorf((z.y-R)/.02f);Y<=floorf((z.y+R)/.02f);Y++)for(int Z=floorf((z.z-R)/.02f);Z<=floorf((z.z+R)/.02f);Z++){unsigned k=hs(X_,Y,Z,gB.H);for(int j=gB.st[k];j<gB.st[k+1];j++){int u=gB.it[j];V d=S(bp[u],z);f e=D(d,d);if(e<best){int ok=1;for(int l=0;l<4;l++)if(fabsf(blab[4*u+l]-lab[4*i+l])>.62f)ok=0;if(ok){best=e;bv=u;}}}}
     if(bv>=0){f bd2=1e9;for(int j=bi[bv];j<bi[bv+1];j++){int*q=BT+3*bk[j];f uu,vv;V e=S(clos(z,bp[q[0]],bp[q[1]],bp[q[2]],&uu,&vv),z);f d=D(e,e);if(d<bd2){bd2=d;ct[i]=bk[j];cu[2*i]=uu;cu[2*i+1]=vv;}}}}
    if(n0>0&&n>n0){nrm(x,n0,T,nt0,tn);gb(&gS,x,n0,.016f);R=.022f;for(int i=n0;i<n;i++){V z=x[i];f best=R*R;int bv=-1;
     for(int X_=floorf((z.x-R)/.016f);X_<=floorf((z.x+R)/.016f);X_++)for(int Y=floorf((z.y-R)/.016f);Y<=floorf((z.y+R)/.016f);Y++)for(int Z=floorf((z.z-R)/.016f);Z<=floorf((z.z+R)/.016f);Z++){unsigned k=hs(X_,Y,Z,gS.H);for(int j=gS.st[k];j<gS.st[k+1];j++){int u=gS.it[j];V d=S(x[u],z);f e=D(d,d);if(e<best){best=e;bv=u;}}}
     if(bv>=0){f bd2=1e9;for(int j=ti[bv];j<ti[bv+1];j++){int*q=T+3*tk[j];f uu,vv;V e=S(clos(z,x[q[0]],x[q[1]],x[q[2]],&uu,&vv),z);f d=D(e,e);if(d<bd2){bd2=d;cs[i]=tk[j];su[2*i]=uu;su[2*i+1]=vv;}}}}}
   }
   if(s%8==0&&th>0){f R=th+.004f;gb(&gA,x,n,R);np=0;for(int i=0;i<n;i++){V z=x[i];int cx=floorf(z.x/R),cy=floorf(z.y/R),cz=floorf(z.z/R);for(int X_=cx-1;X_<=cx+1;X_++)for(int Y=cy-1;Y<=cy+1;Y++)for(int Z=cz-1;Z<=cz+1;Z++){unsigned k=hs(X_,Y,Z,gA.H);for(int j=gA.st[k];j<gA.st[k+1];j++){int u=gA.it[j];if(u<=i||(i<n0)!=(u<n0))continue;V d=S(x[u],z);if(D(d,d)>R*R)continue;f r=L(S(rest[u],rest[i]));if(r<th*2.2f)continue;if(np<cap){pr[2*np]=i;pr[2*np+1]=u;pd[np++]=th;}}}}}
   for(int i=0;i<n;i++){p[i]=x[i];if(w[i]==0){x[i]=A(M(pin0[i],1-t),M(pin1[i],t));continue;}v[i].y-=GR_*dt;v[i]=M(v[i],1-drag*dt);f sp=L(v[i]);if(sp>6)v[i]=M(v[i],6/sp);x[i]=A(x[i],M(v[i],dt));}
   f idt2=1/(dt*dt);
   for(int k=0;k<ne;k++){int i=E[2*k],j=E[2*k+1];f ws=w[i]+w[j];if(ws==0)continue;V d=S(x[i],x[j]);f l=L(d);if(l<1e-9f)continue;f lam=-(l-El[k])/(ws+Ec[k]*idt2)/l;x[i]=A(x[i],M(d,lam*w[i]));x[j]=S(x[j],M(d,lam*w[j]));}
   for(int k=0;k<nb;k++){int*q=B+4*k;f*K=Bk+4*k;V z={0,0,0};f ws=0;for(int j=0;j<4;j++){z=A(z,M(x[q[j]],K[j]));ws+=w[q[j]]*K[j]*K[j];}V g=M(z,-1/(ws+Bc[k]*idt2));for(int j=0;j<4;j++)x[q[j]]=A(x[q[j]],M(g,w[q[j]]*K[j]));}
   for(int k=0;k<np&&th>0;k++){int i=pr[2*k],j=pr[2*k+1];V d=S(x[i],x[j]);f l=D(d,d);if(l>=pd[k]*pd[k]||l<1e-14f)continue;l=sqrtf(l);f ws=w[i]+w[j];if(ws==0)continue;f m=.5f*(pd[k]-l)/l/ws;x[i]=A(x[i],M(d,m*w[i]));x[j]=S(x[j],M(d,m*w[j]));V r=S(S(x[i],p[i]),S(x[j],p[j]));x[i]=S(x[i],M(r,smu*w[i]/ws));x[j]=A(x[j],M(r,smu*w[j]/ws));}
   if(teth>0)for(int i=0;i<n;i++)if(w[i]>0){V d=S(x[i],A(M(pin0[i],1-t),M(pin1[i],t)));f l=L(d);if(l>teth)x[i]=S(x[i],M(d,.12f*(l-teth)/l));} // never far from where the skin carries it
   for(int i=0;i<n;i++)if(w[i]>0){for(int side=1;side>=0;side--){int tr=side?cs[i]:ct[i];if(tr<0)continue;V P0,Q0,nn;f u,vv,gap=side?.0016f:skin,m_=side?.25f:mu;if(side){int*q=T+3*tr;u=su[2*i];vv=su[2*i+1];f r=1-u-vv;P0=A(A(M(x[q[0]],r),M(x[q[1]],u)),M(x[q[2]],vv));Q0=A(A(M(p[q[0]],r),M(p[q[1]],u)),M(p[q[2]],vv));nn=A(A(M(tn[q[0]],r),M(tn[q[1]],u)),M(tn[q[2]],vv));}
      else{int*q=BT+3*tr;u=cu[2*i];vv=cu[2*i+1];f r=1-u-vv;P0=A(A(M(BP(q[0]),r),M(BP(q[1]),u)),M(BP(q[2]),vv));Q0=A(A(M(BO(q[0]),r),M(BO(q[1]),u)),M(BO(q[2]),vv));nn=A(A(M(n0_[q[0]],r),M(n0_[q[1]],u)),M(n0_[q[2]],vv));}
      nn=M(nn,1/(L(nn)+1e-9f));f d=D(S(x[i],P0),nn);if(d>=gap)continue;f push=gap-d;if(push>.004f)push=.004f;x[i]=A(x[i],M(nn,push));V r=S(S(x[i],p[i]),S(P0,Q0));r=S(r,M(nn,D(r,nn)));f l=L(r);if(l>1e-9f){f k=m_*push/l;x[i]=S(x[i],M(r,k>1?1:k));}}}
   if(nr>fr){f*q=rod+2*(fr-1),by=q[0]*(1-t)+q[2]*t,bz=q[1]*(1-t)+q[3]*t,R=P[9];for(int i=0;i<n;i++)if(w[i]>0&&fabsf(x[i].x)<P[10]){f dy=x[i].y-by,dz=x[i].z-bz,l=sqrtf(dy*dy+dz*dz);if(l<R&&l>1e-6f){f k=(R-l)/l;if(k*l>.004f)k=.004f/l;x[i].y+=dy*k;x[i].z+=dz*k;}}}
   for(int i=0;i<n;i++)v[i]=M(S(x[i],p[i]),1/dt);
   if(bd>0)for(int k=0;k<ne;k++){int i=E[2*k],j=E[2*k+1];f ws=w[i]+w[j];if(ws==0)continue;V d=M(S(v[i],v[j]),bd/ws);v[i]=S(v[i],M(d,w[i]));v[j]=A(v[j],M(d,w[j]));}
  }
  fwrite(x,12,n,o);if(fr%60==0){f m=0;for(int i=0;i<n;i++)m+=L(v[i]);printf("f %d speed %.3f pairs %d\n",fr,m/n,np);fflush(stdout);}
 }
 fclose(o);return 0;}
