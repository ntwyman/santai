#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;
using Key=unsigned long long;
constexpr int inf=1000000000;
struct State{Key key; int cost;};
struct Level{
 vector<int> slots,used;
 vector<State> states;
 void init(int k){
   int size=64;
   while(size<64*(k+512))size*=2;
   slots.assign(size,-1);
 }
 void clear(){
   for(int h:used)slots[h]=-1;
   states.clear();used.clear();
 }
 void insert(Key key,int cost){
   Key hash=key*0x9e3779b97f4a7c15ULL;
   int h=(hash^(hash>>32))&(slots.size()-1);
   while(slots[h]!=-1){
     auto &s=states[slots[h]];
     if(s.key==key){s.cost=min(s.cost,cost);return;}
     h=(h+1)&(slots.size()-1);
   }
   slots[h]=states.size();used.push_back(h);
   states.push_back({key,cost});
 }
 void trim(int k,int total,int mode){
   if((int)states.size()<=k)return;
   nth_element(states.begin(),states.begin()+k-1,states.end(),
               [](State a,State b){return a.cost<b.cost;});
   int cut=states[k-1].cost;
   int pools[512];
   fill_n(pools,total+1,inf);
   int j=0;
   for(auto s:states){
     if(s.cost<cut){states[j++]=s;continue;}
     int r=mode==0?0:s.key&511;
     if(mode==2)r=min(r,total-r);
     pools[r]=min(pools[r],s.cost);
   }
   states.resize(j);
   for(int r=0;r<=total;r++)if(pools[r]<inf)
     states.push_back({(Key(min(r,total-r))<<9)+max(r,total-r),pools[r]});
 }
};
// Digits from least significant to most significant are largest to smallest.
Key add(Key key,int r){
  if(!r)return key;
  if(key>>54){ // Merge two smallest after insertion.
    int lo=key>>54,second=(key>>45)&511;
    key&=(1ULL<<54)-1;
    if(r<=second)r+=lo;
    else{
       key&=(1ULL<<45)-1;
       key=add(key,lo+second);
    }
  }
  int shift=0;
  while(((key>>shift)&511)>Key(r))shift+=9;
  Key mask=(1ULL<<shift)-1;
  return (key&mask)+(Key(r)<<shift)+((key&~mask)<<9);
}
int main(int argc,char** argv){
 int n,w,l;
 if(argc!=4||!(cin>>n>>w>>l))return 1;
 int mode=atoi(argv[1]),k=atoi(argv[2]),d=atoi(argv[3]);
 if(n<1||w<1||l<0||mode<0||mode>5||k<1||k>100000||d<1||d>4||
    1LL*d*w>=512||(1LL*n+l)*d>=inf)return 1;
 vector<int> c(n);
 for(auto &x:c)if(!(cin>>x)||x<0||x>w)return 1;
 vector<Level> levels(d),next(d);
 for(auto &z:levels)z.init(k);
 for(auto &z:next)z.init(k);
 levels[0].insert(0,0);
 int far=inf,s=0;
 long long total=0;
 for(int i=n-1;i>=0;i--){
   int x=c[i],rise=i==n-1||x>s,u=1+(i==0?l:0);
   s+=w*rise-x;
   total+=rise*(i+1+l);
   for(auto &a:next)a.clear();
   int f=far;
   if(rise&&far<inf)next.back().insert(s+w*(d-1),far+u*(d-1));
   for(int e=0;e<d;e++)for(auto [key,v]:levels[e].states){
      int t=e-rise;
      // Exact-fit exchange in the relaxed residual bins.
      if(t>=0 && x>0){
         int j=0;
         while(j<63 && ((key>>j)&511)>Key(x))j+=9;
         if(j<63 && ((key>>j)&511)==Key(x)){
           Key mask=(1ULL<<j)-1;
           next[t].insert((key&mask)+((key>>9)&~mask),v+t*u);
           continue;
         }
      }
      if(t>=0){
         if(!x)next[t].insert(key,v+t*u);
         else for(int j=0,last=-1;j<63;j+=9){
           int a=(key>>j)&511;
           if(a<x)break;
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
   for(int e=0;e<d;++e){
      int limit=k;
      if(mode==3)limit=k>>e;
      if(mode==4)limit=k>>(d-1-e);
      if(mode==5&&e>=2)limit=k>>2;
      next[e].trim(max(1,limit),s+w*e,mode>=3?0:mode);
   }
   levels.swap(next);
 }
 for(auto &a:levels)for(auto st:a.states)far=min(far,st.cost);
 cout<<total+far<<endl;
}
