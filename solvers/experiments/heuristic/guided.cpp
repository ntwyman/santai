// Restricted reverse DP for positive sizes, W=100, L=3.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <deque>
using namespace std;
using Key = array<unsigned char,24>;
struct Hash {
    size_t operator()(Key k) const {
        unsigned h=0;
        for(auto r:k){ if(!r) break; h=101*h+r; }
        return h;
    }
};
struct Step {unsigned short parent:11; unsigned short slot:5;};
struct Node {Key key; long long gap; Step step; long long rank;};
int main(int argc,char **argv){
    if(argc!=3) return 1;
    int width=stoi(argv[1]), mods=stoi(argv[2]);
    if(width<1 || width>336) return 1;
    vector<int> c;
    vector<int> pressure;
    for(int x,y;cin>>x>>y;){c.push_back(x);pressure.push_back(y);}
    vector<Node> cur(1), next;
    deque<Step> trace;
    vector<size_t> offset(c.size());
    constexpr int N=65536;
    vector<int> gen(N,-1),pos(N);
    vector<long long> mingap(c.size()+16);

    for(int i=int(c.size())-1;i>=0;--i){
        int x=c[i];
        int dp[101]={}, tmp[101]={};
        for(int t=max(i-32,0);t<i;t++){
            for(int r=1;r<=100;r++){
                int s=c[t];
                tmp[r]=min(dp[r]+r,(r>=s)?dp[r-s]+r-s:100000);
            }
            copy(tmp,tmp+101,dp);
        }
        next.clear();
        for(int p=0;p<int(cur.size());p++){
            Key a=cur[p].key;
            for(int j=0;j<24;j++){
                if(!x && j) break;
                if(j && a[j]==a[j-1]) continue;
                if(a[j] && a[j]<x) continue;
                bool freshbin=!a[j];
                Key b=a;
                if(x) b[j]=(a[j]?a[j]:100)-x;
                int k=j;
                if(freshbin){
                    while(k && b[k]>b[k-1]){ swap(b[k],b[k-1]); k--; }
                }else{
                    while(k+1<24 && b[k]<b[k+1]){ swap(b[k],b[k+1]); k++; }
                }
                int slack=0, irregular=0;
                for(int r:b){if(!r) break; slack+=r;
                    if(mods<0) {
                        if((r==1 || r==3) && i>20){ slack=2000; break; }
                        irregular+=(3*r)%5;
                    }}
                if(slack>1499) continue;
                long long gap=cur[p].gap+(slack/100)*(i?1:4);
                unsigned int h=Hash{}(b);
                h=(h*2654435761u)>>16;
                while(gen[h]==i && next[pos[h]].key!=b) h=(h+1)%N;
                bool fresh=gen[h]!=i;
                if(fresh){gen[h]=i; pos[h]=next.size();}
                if(!fresh && next[pos[h]].gap<=gap) continue;
                long long rank=gap*100+600*(irregular/5);
                int repeats=0, last=-1;
                for(int r:b){ if(!r) break;
                    repeats=r==last?repeats+1:0;
                    rank+=abs(mods)+dp[r]+90*repeats;
                    last=r;
                }
                Node v={b,gap,{(unsigned short)p,(unsigned char)j},rank};
                if(fresh) next.push_back(v);
                else next[pos[h]]=v;
                if(freshbin) break;
            }
        }
        if(next.empty()){for(auto r:cur[0].key) cerr<<int(r)<<" ";cerr<<"dead end at "<<i<<"\n";return 2;}
        auto lessCost=[](const Node& a,const Node& b){
            if(a.rank!=b.rank) return a.rank<b.rank;
            return a.key<b.key;
        };
        mingap[i]=min_element(next.begin(),next.end(),[](auto& a,auto& b){return a.gap<b.gap;})->gap;
        int allowed=width;
        if(next.size()>size_t(width) && x>=30) allowed=width*3/2;
        if(mingap[i]-mingap[i+16]>=6) allowed=width*3;
        if(mingap[i]-mingap[i+16]>=10) allowed=width*6;
        if(pressure[i]>=8) allowed=max(allowed,width*3);
        if(pressure[i]>=12) allowed=width*6;
        if(int(next.size())>allowed){
            nth_element(next.begin(),next.begin()+allowed,next.end(),lessCost);
            next.resize(allowed);
        }
        offset[i]=trace.size();
        for(auto &v:next) trace.push_back(v.step);
        cur.swap(next);
    }
    int p=0;
    for(int j=1;j<int(cur.size());j++) if(cur[j].gap<cur[p].gap) p=j;
    cout<<cur[p].gap<<'\n';
    vector<int> slots;
    for(size_t i=0;i<c.size();i++){
        Step s=trace[offset[i]+p];
        slots.push_back(s.slot);
        p=s.parent;
    }
    for(auto it=slots.rbegin();it!=slots.rend();it++) cout<<*it<<' ';
}
