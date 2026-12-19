// Reverse DP on a service relaxation. A slot unit is five pounds. High bits track wasted pounds.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Key=uint64_t;
constexpr int INF=1000000000;
constexpr Key MASK=(1ULL<<60)-1;
constexpr int D=15;
int credit(int debt,int twos){return (2*debt+5-twos)%5;}
int inc(int debt){return debt+1==D?D-5:debt+1;}
struct State {Key packed; int cost;};
struct Layer{
 vector<int> slots,used;
 vector<State> states;
 explicit Layer(int width):slots(64,-1){
    while(int(slots.size())<64*(width+8))slots.resize(slots.size()*2,-1);
 }
 void clear(){
    for(int h:used) slots[h]=-1;
    used.clear();states.clear();
 }
 void put(Key k,int cost){
    auto hash=k*0x9e3779b97f4a7c15ULL;
    int h=(hash^(hash>>32))&(slots.size()-1);
    while(slots[h]!=-1){
        auto &a=states[slots[h]];
        if(a.packed==k){a.cost=min(a.cost,cost);return;}
        h=(h+1)&(slots.size()-1);
    }
    slots[h]=states.size();used.push_back(h);states.push_back({k,cost});
 }
 void trim(int k,int slack,int twos){
    if(int(states.size())<=k)return;
    nth_element(states.begin(),states.begin()+k-1,states.end(),[](State a,State b){return a.cost<b.cost;});
    int cut=states[k-1].cost;
    int cheapest[D],j=0; fill_n(cheapest,D,INF);
    for(auto st:states){
       if(st.cost<cut){states[j++]=st;continue;}
       int r=st.packed>>60;
       cheapest[r]=min(cheapest[r],st.cost);
    }
    states.resize(j);
    for(int r=0;r<D;r++)if(cheapest[r]<INF){
        int live=slack-r-2*credit(r,twos);assert(live>=0&&live%5==0);
        states.push_back({(Key(r)<<60)+Key(live/5),cheapest[r]});
    }
 }
};
Key add(Key key,int x){
    if(!x)return key;
    if(key>>54){
        int last=key>>54,second=(key>>48)&63;
        key&=(1ULL<<54)-1;
        if(x<=second)x+=last;
        else key=add(key&((1ULL<<48)-1),last+second);
    }
    int sh=0;
    while(((key>>sh)&63)>Key(x))sh+=6;
    Key mask=(1ULL<<sh)-1;
    return (key&mask)+(Key(x)<<sh)+((key&~mask)<<6);
}
int main(int argc,char **argv){
 int n,k;
 if(argc!=2||!(cin>>n)||n<1||n>300000)return 1;
 k=atoi(argv[1]); if(k<1||k>100000)return 1;
 vector<int> c(n);
 for(auto& x:c)if(!(cin>>x)||x<=0||x>100||(x!=2 && x%5))return 1;
 vector<Layer> cur(3,Layer(k)),next(3,Layer(k));
 array<int,D> far;
 far.fill(INF);
 int slack=0,twos=0;
 cur[0].put(0,0);
 long long base=0;
 for(int i=n-1;i>=0;i--){
    int rise=c[i]>slack,u=i?1:4;
    slack+=100*rise-c[i];
    if(rise)base+=i+4;
    for(auto& v:next)v.clear();
    auto f=far;
    int after=(twos+(c[i]==2))%5;
    for(int debt=0;debt<D;debt++)if(far[debt]<INF){
        auto stay=[&](int z){
            f[z]=min(f[z],far[debt]);
            if(rise){
                int live=slack+200-z-2*credit(z,after);
                assert(live>=0&&live%5==0);
                next[2].put((Key(z)<<60)+Key(live/5),far[debt]+2*u);
            }
        };
        stay(debt);
        if(c[i]==2 && credit(debt,twos)==0)stay(inc(debt));
    }
    for(int e=0;e<3;e++)for(auto state:cur[e].states){
        Key p=state.packed; int v=state.cost;
        int t=e-rise;
        int debt=p>>60;
        Key key=p&MASK;
        if(c[i]==2 && credit(debt,twos)){
            assert(t>=0);
            next[t].put((Key(debt)<<60)+key,v+t*u);
            continue;
        }
        auto place=[&](int x,int remaining){
            Key tag=Key(remaining)<<60;
            if(t>=0){
                int j=0;
                while(j<60 && ((key>>j)&63)>Key(x))j+=6;
                if(j<60 && ((key>>j)&63)==Key(x)){
                    Key mask=(1ULL<<j)-1;
                    next[t].put(tag+(key&mask)+((key>>6)&~mask),v+t*u);
                    return;
                }
                for(int a=0,last=-1;a<j;a+=6){
                    int r=(key>>a)&63;
                    if(r==last)continue;
                    last=r;
                    Key m=(1ULL<<a)-1;
                    next[t].put(tag+add((key&m)+((key>>6)&~m),r-x),v+t*u);
                }
            }
            if(t+1==3)f[remaining]=min(f[remaining],v);
            else next[t+1].put(tag+add(key,20-x),v+(t+1)*u);
        };
        if(c[i]==2){place(1,inc(debt));place(2,debt);}
        else place(c[i]/5,debt);
    }
    for(int z=0;z<D;z++)far[z]=min(INF,f[z]+3*u);
    twos=after;
    for(int e=0;e<3;e++)next[e].trim(k,slack+100*e,twos);
    cur.swap(next);
 }
 int ans=*min_element(far.begin(),far.end());
 for(auto& a:cur)for(auto st:a.states)ans=min(ans,st.cost);
 cout<<base+ans<<'\n';
}
