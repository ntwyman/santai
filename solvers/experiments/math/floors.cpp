#include <algorithm>
#include <fstream>
#include <cstdlib>
#include <iostream>
#include <vector>
using namespace std;
#ifndef SLOTS
#define SLOTS 7
#endif
static_assert(SLOTS==7 || SLOTS==12);
#if SLOTS == 7
using Key=unsigned long long;
#else
using Key=__uint128_t;
#endif
constexpr int inf=1000000000;
struct Event{int prev,i,type,e,cost;};
vector<Event> events(1);
int record(int prev,int i,int type,int e,int cost){
  if(prev<0)prev=record(~prev,i,1,e,cost);
  events.push_back({prev,i,type,e,cost});
  return events.size()-1;
}
struct State{Key key; int cost,link;};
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
 void insert(Key key,int cost,int link=0){
   unsigned long long hash=key;
#if SLOTS == 12
   hash^=(key>>64)*0x517cc1b727220a95ULL;
#endif
   hash*=0x9e3779b97f4a7c15ULL;
   int h=(hash^(hash>>32))&(slots.size()-1);
   while(slots[h]!=-1){
     auto &s=states[slots[h]];
     if(s.key==key){if(cost<s.cost){s.cost=cost;s.link=link;}return;}
     h=(h+1)&(slots.size()-1);
   }
   slots[h]=states.size();used.push_back(h);
   states.push_back({key,cost,link});
 }
 void trim(int k,int total,int i,int e){
   if((int)states.size()<=k)return;
   nth_element(states.begin(),states.begin()+k-1,states.end(),
               [](State a,State b){return a.cost<b.cost;});
   int cut=states[k-1].cost;
   int j=0,id=0;
   for(auto s:states){
     if(s.cost<cut)states[j++]=s;
     else if(s.cost==cut)id=s.link;
   }
   states.resize(j);
   states.push_back({Key(total),cut,record(id,i,2,e,cut)});
 }
};
// Digits from least significant to most significant are largest to smallest.
Key add(Key key,int r){
  if(!r)return key;
  if(key>>(9*(SLOTS-1))){ // Merge two smallest after insertion.
    int lo=key>>(9*(SLOTS-1)),second=(key>>(9*(SLOTS-2)))&511;
    key&=(Key(1)<<(9*(SLOTS-1)))-1;
    if(r<=second)r+=lo;
    else{
       key&=(Key(1)<<(9*(SLOTS-2)))-1;
       key=add(key,lo+second);
    }
  }
  int shift=0;
  while(((key>>shift)&511)>Key(r))shift+=9;
  Key mask=(Key(1)<<shift)-1;
  return (key&mask)+(Key(r)<<shift)+((key&~mask)<<9);
}
int main(int argc,char** argv){
 int n,w,l;
 if(argc!=6||!(cin>>n>>w>>l))return 1;
 int mode=atoi(argv[1]),k=atoi(argv[2]),d=atoi(argv[3]);
 if(n<1||w<1||l<0||mode<0||mode>1||k<1||k>100000||d<1||d>4||
    1LL*d*w>=512||(1LL*n+l)*d>=inf)return 1;
 vector<int> c(n);
 for(auto &x:c)if(!(cin>>x)||x<0||x>w)return 1;
 vector<Level> levels(d),next(d);
 for(auto &z:levels)z.init(k);
 for(auto &z:next)z.init(k);
 levels[0].insert(0,0);
 vector<int> boosts(n,0);
 if(mode)for(int &z:boosts)if(!(cin>>z)||z<0||z>k)return 1;
 vector<int> floor((d+1)*n);
 if(string(argv[4])!="-"){
    ifstream src(argv[4]);
    for(int &x:floor)if(!(src>>x))return 1;
 }
 ofstream out(argv[5]);
 if(!out)return 1;
 int far=inf,s=0,farLink=0;
 long long total=0;
 for(int i=n-1;i>=0;i--){
   int x=c[i],rise=i==n-1||x>s,u=1+(i==0?l:0);
   s+=w*rise-x;
   total+=rise*(i+1+l);
   for(auto &a:next)a.clear();
   int f=far,fl=farLink;
   if(rise&&far<inf)next.back().insert(s+w*(d-1),far+u*(d-1),record(farLink,i,4,d-1,far+u*(d-1)));
   for(int e=0;e<d;e++)for(auto [key,v,id]:levels[e].states){
      int t=e-rise;
      // Exact-fit exchange in the relaxed residual bins.
      if(t>=0 && x>0){
         int j=0;
         while(j<9*SLOTS && ((key>>j)&511)>Key(x))j+=9;
         if(j<9*SLOTS && ((key>>j)&511)==Key(x)){
           Key mask=(Key(1)<<j)-1;
           next[t].insert((key&mask)+((key>>9)&~mask),v+t*u,id);
           continue;
         }
      }
      if(t>=0){
         if(!x)next[t].insert(key,v+t*u,id);
         else for(int j=0,last=-1;j<9*SLOTS;j+=9){
           int a=(key>>j)&511;
           if(a<x)break;
           if(a==last)continue;
           last=a;
           Key mask=(Key(1)<<j)-1;
           Key rest=(key&mask)+((key>>9)&~mask);
           next[t].insert(add(rest,a-x),v+t*u,id);
         }
      }
      if(t+1==d){if(v<f){f=v;fl=~id;}}
      else next[t+1].insert(add(key,w-x),v+(t+1)*u,(key>>(9*(SLOTS-1)) && w>x)?~id:id);
   }
   far=min(inf,f+d*u);farLink=fl<0?record(~fl,i,3,d,far):fl;
   // Keep level minima before trimming, lift by any earlier proof.
   int *row=floor.data()+i*(d+1);
   int minima[5];
   minima[d]=far;
   far=max(far,row[d]);
   for(int e=0;e<d;++e){
      minima[e]=inf;
      for(auto &st:next[e].states){
        minima[e]=min(minima[e],st.cost);
        st.cost=max(st.cost,row[e]);
      }
      next[e].trim(k+boosts[i],s+w*e,i,e);
      for(auto &v:next[e].states)if(v.link<0)v.link=record(~v.link,i,1,e,v.cost);
   }
   for(int e=0;e<=d;e++){
      int lower=inf;
      for(int y=0;y<=d;y++)if(minima[y]<inf)
        lower=min(lower,minima[y]+max(0,e-y)*u);
      row[e]=max(row[e],lower);
   }
   levels.swap(next);
   if(events.size()>2000000){
      vector<int> map(events.size());
      auto mark=[&](int j){while(j&&!map[j]){map[j]=1;j=events[j].prev;}};
      mark(farLink);
      for(auto &a:levels)for(auto st:a.states)mark(st.link);
      int h=1;
      for(int j=1;j<(int)map.size();++j)if(map[j]){
          map[j]=h;events[h]=events[j];events[h].prev=map[events[h].prev];h++;
      }
      events.resize(h);farLink=map[farLink];
      for(auto &a:levels)for(auto &st:a.states)st.link=map[st.link];
   }
 }
 for(auto &a:levels)for(auto st:a.states)if(st.cost<far){far=st.cost;farLink=st.link;}
 for(int x:floor)out<<x<<" " ;
 cout<<total+far<<'\n';
 while(farLink){
    auto z=events[farLink];
    cout<<z.i<<' '<<z.type<<' '<<z.e<<' '<<z.cost<<'\n';
    farLink=z.prev;
 }
}
