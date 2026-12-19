// Reuse the audited Round 4 packed representation and pooling operation.
#include "packed.hpp"
#include <cassert>
#include <cstdint>

// Compute a bound on the excess charged at cuts h,h-1,...,l+1.
// Include cut 0, weighted by 1+L, only in the last interval.
int main(int argc,char** argv){
 int n,w,l,k,d,m;
 if(argc!=3||!(cin>>n>>w>>l>>m))return 1;
 k=atoi(argv[1]);d=atoi(argv[2]);
 if(n<1||w<1||l<0||k<1||k>100000||d<3||d>4||1LL*d*w>=512||
    (1LL*n+l+1)*d>=inf)return 1;
 vector<int> c(n);
 for(int &x:c)if(!(cin>>x)||x<1||x>w)return 1;
 vector<Level> levels(d),next(d);
 for(auto &a:levels)a.init(k);
 for(auto &a:next)a.init(k);
 for(int z=0;z<m;z++){
   int hi,lo,limit;
   cin>>hi>>lo>>limit;
   assert(0<=lo&&lo<hi&&hi<=n&&limit>=0);
   for(auto& a:levels)a.clear();
   levels[0].insert(0,0);
   if(hi<n)for(int e=2;e<d;e++)levels[e].insert(e*w,e);
   int far=hi==n?inf:d;
   int s=0,result=0;
   for(int i=hi-1;i>=lo && result<limit;i--){
     int x=c[i],rise=x>s,u=i==0?1+l:i==lo?0:1;
     s+=w*rise-x;
     for(auto &a:next)a.clear();
     int f=far;
     if(rise&&far<inf)next.back().insert(s+w*(d-1),far+u*(d-1));
     for(int e=0;e<d;e++)for(auto [key,v]:levels[e].states){
       if(v>=limit)continue;
       int t=e-rise;
       if(t>=0){
         int p=0;
         while(p<63&&((key>>p)&511)>Key(x))p+=9;
         if(p<63&&((key>>p)&511)==Key(x)){
           Key mask=(1ULL<<p)-1;
           next[t].insert((key&mask)+((key>>9)&~mask),v+t*u);
           continue;
         }
         for(int j=0,last=-1;j<p;j+=9){
           int a=(key>>j)&511;
           if(a==last)continue;
           last=a;
           Key mask=(1ULL<<j)-1;
           Key rest=(key&mask)+((key>>9)&~mask);
           next[t].insert(add(rest,a-x),v+t*u);
         }
       }
       if(t+1==d)f=min(f,v);
       else next[t+1].insert(add(key,w-x),v+(t+1)*u);
     }
     far=min(inf,f+d*u);
     result=min(limit,far);
     for(int e=0;e<d;e++){
       next[e].trim(k,s+w*e,0);
       for(auto a:next[e].states)result=min(result,a.cost);
     }
     levels.swap(next);
   }
   cout<<hi<<" "<<lo<<" "<<result<<"\n";
 }
 return 0;
}
