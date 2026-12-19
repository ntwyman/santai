// Slack in pounds. Each state is up to seven sorted capacity bundles, encoded in base 512.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <unordered_map>
#include <array>
using namespace std;
using Key=unsigned long long;
using Level=unordered_map<Key,int>;
constexpr int inf=1000000000;
int main(int argc,char** argv) {
 int n,w,l;
 if(argc!=4 || !(cin>>n>>w>>l))return 1;
 int mode=atoi(argv[1]), cap=atoi(argv[2]), depth=atoi(argv[3]);
 if(n<1 || w<1 || l<0 || depth<1 || depth>4 || 1LL*w*depth>=512 ||
    (1LL*n+l)*depth>=inf || cap<1 || mode<0 || mode>4)return 1;
 vector<int> c(n);
 for(auto &x:c)if(!(cin>>x) || x<0 || x>w)return 1;
 vector<Level> states(depth), nxt(depth);
 states[0][0]=0;
 int far=inf,s=0;
 long long total=0;
 for(int i=n-1;i>=0;--i){
   int x=c[i],rise=(i==n-1||x>s),u=1+(i==0?l:0);
   s+=w*rise-x;
   total+=rise*(i+1+l);
   for(auto &d:nxt)d.clear();
   int f=far;
   if(rise&&far<inf)nxt.back()[s+w*(depth-1)]=far+u*(depth-1);
   for(int e=0;e<depth;++e)for(auto entry:states[e]){
     Key key=entry.first;
     int v=entry.second;
     if(mode==4){
       array<int,8> a{};
       for(int j=0;j<7;++j){a[j]=key&511;key>>=9;}
       auto record=[&](int t){
         auto b=a;
         sort(b.begin(),b.end());
         if(b[0]){
           b[1]+=b[0];
           sort(b.begin()+1,b.end());
         }
         Key k=0;
         for(int j=1;j<8;j++)k=(k<<9)+b[j];
         auto [it,added]=nxt[t].emplace(k,v+t*u);
         if(!added)it->second=min(it->second,v+t*u);
       };
       int t=e-rise;
       if(t>=0)for(int j=0;j<7&&a[j]>=x;++j){
          if(j&&a[j]==a[j-1])continue;
          a[j]-=x;
          record(t);
          a[j]+=x;
       }
       if(t+1==depth)f=min(f,v);
       else{a[7]=w-x;record(t+1);}
       continue;
     }
     int a=key>>18,b=(key>>9)&511,h=key&511;
     auto emit=[&](int t,int p,int q,int r){
       if(p>q)swap(p,q);
       if(q>r)swap(q,r);
       if(p>q)swap(p,q);
       int k=(p<<18)+(q<<9)+r;
       auto [it,added]=nxt[t].emplace(k,v+t*u);
       if(!added)it->second=min(it->second,v+t*u);
     };
     int t=e-rise;
     if(t>=0){
       if(a>=x)emit(t,a-x,b,h);
       if(b>=x&&b!=a)emit(t,a,b-x,h);
       if(h>=x&&h!=b)emit(t,a,b,h-x);
     }
     if(t+1==depth)f=min(f,v);
     else if(!a)emit(t+1,w-x,b,h);
     else{
       int m=w-x,p=a,q=b,r=h;
       if(m>p)swap(m,p);
       if(p>q)swap(p,q);
       if(q>r)swap(q,r);
       if(mode==0)emit(t+1,m+p,q,r);
       else if(mode==1)emit(t+1,m,p,q+r);
       else if(mode==2)emit(t+1,m+r,p,q);
       else emit(t+1,m,p+q,r);
     }
   }
   far=min(inf,f+depth*u);
   for(int e=0;e<depth;++e){
      auto &d=nxt[e];
      if((int)d.size()<=cap)continue;
      vector<int> costs;
      for(auto [k,v]:d)costs.push_back(v);
      nth_element(costs.begin(),costs.begin()+cap-1,costs.end());
      int cut=costs[cap-1];
      for(auto it=d.begin();it!=d.end();){
         if(it->second>=cut)it=d.erase(it);
         else ++it;
      }
      d.emplace(s+w*e,cut);
   }
   states.swap(nxt);
 }
 for(auto &d:states)for(auto [k,v]:d)far=min(far,v);
 cout<<total+far<<endl;
}
