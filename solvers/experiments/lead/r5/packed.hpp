// Round 4 layer operations from ../combined.cpp, without its command line.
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
