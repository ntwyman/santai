// Reverse DP on a service relaxation. Weight units are fifths of 100.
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
int mode;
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
 void trim(int k,int slack){
    if(int(states.size())<=k)return;
    nth_element(states.begin(),states.begin()+k-1,states.end(),[](State a,State b){return a.cost<b.cost;});
    int cut=states[k-1].cost;
    // Bound extra rows by k/8, allowing at least one per credit.
    int cheapest[320], ids[320], count=0,j=0;
    fill_n(cheapest,320,INF);
    for(auto st:states){
       if(st.cost<cut){states[j++]=st;continue;}
       int r=st.packed>>60;
       int x=st.packed&63;
       int available=(slack-2*r)/5;
       if(mode==0)x=0;
       if(mode==2){
           int left=0,right=0;
           for(Key p=st.packed&MASK;p;p>>=6){
               if(left>right)swap(left,right);
               left+=p&63;
           }
           x=min(left,right);
       }
       x=min(x,available-x);
       int id=64*r+x;
       if(cheapest[id]==INF)ids[count++]=id;
       cheapest[id]=min(cheapest[id],st.cost);
    }
    states.resize(j);
    if(count>max(5,k/8)){
        int pooled[5]={INF,INF,INF,INF,INF};
        for(int i=0;i<count;i++){
            int r=ids[i]/64;
            pooled[r]=min(pooled[r],cheapest[ids[i]]);
        }
        count=0;
        for(int r=0;r<5;r++)if(pooled[r]!=INF){
            ids[count++]=64*r;
            cheapest[64*r]=pooled[r];
        }
    }
    for(int i=0;i<count;i++){
        int id=ids[i],r=id/64,x=id%64;
        int y=(slack-2*r)/5-x;
        assert(y>=x && y<64);
        states.push_back({(Key(r)<<60)+(Key(x)<<6)+y,cheapest[id]});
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
 if(argc!=3||!(cin>>n)||n<1||n>300000)return 1;
 mode=atoi(argv[2]);if(mode<0||mode>2)return 1;
 k=atoi(argv[1]); if(k<1||k>100000)return 1;
 vector<int> c(n);
 for(auto& x:c)if(!(cin>>x)||x<=0||x>100||(x!=2 && x%5))return 1;
 vector<Layer> cur(3,Layer(k)),next(3,Layer(k));
 int far=INF,slack=0;
 cur[0].put(0,0);
 long long base=0;
 for(int i=n-1;i>=0;i--){
    int rise=c[i]>slack,u=i?1:4;
    slack+=100*rise-c[i];
    if(rise)base+=i+4;
    for(auto& v:next)v.clear();
    int f=far;
    if(rise && far<INF)for(int r=0;r<5;r++)
        next[2].put((Key(r)<<60)+Key((slack+200-2*r)/5),far+2*u);
    for(int e=0;e<3;e++)for(auto state:cur[e].states){
        Key p=state.packed; int v=state.cost;
        int t=e-rise;
        int credit=p>>60;
        Key key=p&MASK;
        if(c[i]==2 && credit){
            assert(t>=0);
            next[t].put((Key(credit-1)<<60)+key,v+t*u);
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
            if(t+1==3)f=min(f,v);
            else next[t+1].put(tag+add(key,20-x),v+(t+1)*u);
        };
        if(c[i]==2){place(1,1);place(2,4);}
        else place(c[i]/5,credit);
    }
    far=min(INF,f+3*u);
    for(int e=0;e<3;e++)next[e].trim(k,slack+100*e);
    cur.swap(next);
 }
 for(auto& a:cur)for(auto st:a.states)far=min(far,st.cost);
 cout<<base+far<<'\n';
}
