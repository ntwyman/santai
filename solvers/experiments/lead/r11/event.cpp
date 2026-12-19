// Historical reproduction. Disregard both except rows (see report).
#include <algorithm>
#include <iostream>
#include <map>
#include <vector>
#include <cassert>
#include <ctime>
using namespace std;
struct Value {int v=1000000,w=1000000; string path;};
using Layer=map<pair<int,string>,Value>;
int main(){
 int n,opt; cin>>n>>opt;
 vector<int>a(n),b(n+1),s(n+1);
 for(int& x:a)cin>>x;
 int base=0;
 for(int i=n-1;i>=0;i--){
   s[i]=s[i+1]+a[i]; b[i]=(s[i]+99)/100;
   base+=b[i]*(i?1:4);
 }
 map<pair<int,int>,int> cuts;
 // C = clip, A = aggregate (includes clip), M = merge, T = trim
 int target=n==99?60:n==141?22:80;
 for(string mode:{"ATMc","Tonly","ATMexcept","Texcept"}){
   auto begin=clock();
   auto has=[&](char x){return mode.find(x)!=string::npos;};
   int H=has('A')?4:n+1;
   vector<Layer>d(n+2);
   d[0][{0,""}]={0,0,""};
   size_t peak=0;
   for(int i=n-1;i>=0;i--){
     vector<Layer> next(n+2);
     int rise=b[i]-b[i+1];
     auto emit=[&](int e,int r,string z,int v,int w,const string& path,char action){
       v+=(has('C')?min(e,4):e)*(i?1:4);
       int low=v;
       for(int j=i-1;j>=0 && e>b[j]-b[i];j--)
         low+=min(e-b[j]+b[i],has('C')?4:n+1)*(j?1:4);
       if(!has('c') && low>opt-base)return;
       sort(z.begin(),z.end());
       if(has('M') && z.size()>10){
         z[1]+=z[0]; z.erase(0,1);sort(z.begin(),z.end());action='m';
       }
       auto& dst=next[e][{r,z}];
       dst.w=min(dst.w,w);
       if(v<dst.v){dst.v=v;dst.path=path+char('0'+e)+action;}
     };
     for(int e=0;e<=min(n,H);e++)for(auto& item:d[e]){ auto& key=item.first;auto& val=item.second;
       int r=key.first;string z=key.second;
       auto place=[&](int x,int t){
         int w=val.w+(a[i]==2 && x==1);
         auto put=[&](int q,string slots,char act){emit(q,t,slots,val.v,w,val.path,act);};
         if(e==H){
           put(H,"",'s');
           int left=100*(b[i]+3)-s[i]-2*t-w;
           if(rise && left>=0)put(3,left>=5?string(1,left/5):"",'x');
           return;
         }
         int q=e-rise;
         if(!x){put(q,z,'u');return;}
         auto j=z.find(char(x));
         if(j!=string::npos){put(q,z.substr(0,j)+z.substr(j+1),'f');return;}
         for(int k=0;k<int(z.size());k++)if(z[k]>x && (!k||z[k]!=z[k-1])){
           string y=z;y[k]-=x;put(q,y,'f');
         }
         if(q+1==H)put(H,"",'a');
         else put(q+1,z+char(20-x),'o');
       };
       if(a[i]!=2)place(a[i]/5,r);
       else if(r)place(0,r-1);
       else {place(1,1);place(2,4);}
     }
     for(int e=0;e<4;e++){
       auto& l=next[e];auto pos=make_pair(i,e);
       if(has('c') && l.size()>2048){
         vector<int> v;for(auto& p:l)v.push_back(p.second.v);
         sort(v.begin(),v.end());cuts[pos]=v[2047];
       }
       bool hit=i==target && e==(n==103?2:1);
       if((mode=="Tonly" ? hit : has('c') || !hit) && cuts.count(pos)){
         map<int,Value> pools;
         for(auto it=l.begin();it!=l.end();){
           auto& v=it->second;
           if(v.v<cuts[pos]){++it;continue;}
           auto& p=pools[it->first.first];
           int w=min(v.w,p.w);
           if(v.v<p.v)p=v;
           p.w=w;it=l.erase(it);
         }
         for(auto& [r,p]:pools){
           int x=(100*(b[i]+e)-s[i]-2*r-p.w)/5;
           auto& y=l[{r,x?string(1,x):""}];
           int w=min(y.w,p.w);
           if(p.v<y.v){y=p;y.path.back()='p';}
           y.w=w;
         }
       }
     }
     d.swap(next);
     size_t total=0;for(auto& l:d)total+=l.size();
     peak=max(peak,total);
     if(total>350000){d.clear();break;}
   }
   Value best;
   for(auto& l:d)for(auto& p:l)if(p.second.v<best.v)best=p.second;
   cout<<mode<<" "<<(d.empty()?-1:base+best.v)<<" "<<peak<<" "<<double(clock()-begin)/CLOCKS_PER_SEC<<" ";
   for(int i=0;i<int(best.path.size());i+=2)
     if(best.path[i]!='0'||best.path[i+1]=='p')cout<<n-1-i/2<<best.path.substr(i,2)<<" ";
   cout<<endl;
 }
}
