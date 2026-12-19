// Restricted reverse DP for positive sizes, W=100, L=3.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
using Key = array<unsigned char,24>;
struct Hash {
    size_t operator()(Key k) const {
        unsigned h=0;
        for(auto r:k){ if(!r) break; h=101*h+r; }
        return h;
    }
};
struct Step {unsigned short parent; unsigned char slot;};
struct Node {Key key; long long gap; Step step; long long rank;};
int main(int argc,char **argv){
    if(argc!=3) return 1;
    int width=stoi(argv[1]), mods=stoi(argv[2]);
    if(width<1 || width>40000) return 1;
    vector<int> c;
    for(int x;cin>>x;) c.push_back(x);
    vector<Node> cur(1), next;
    vector<Step> trace;
    vector<size_t> offset(c.size());
    unordered_map<Key,int,Hash> pos;
    trace.reserve(c.size()*size_t(width)*3/2);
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
        next.clear(); pos.clear();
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
                auto [it,fresh]=pos.try_emplace(b,next.size());
                if(!fresh && next[it->second].gap<=gap) continue;
                long long rank=gap*100+600*(irregular/5);
                int repeats=0, last=-1;
                for(int r:b){ if(!r) break;
                    repeats=r==last?repeats+1:0;
                    rank+=abs(mods)+dp[r]+90*repeats;
                    last=r;
                }
                Node v={b,gap,{(unsigned short)p,(unsigned char)j},rank};
                if(fresh) next.push_back(v);
                else next[it->second]=v;
                if(freshbin) break;
            }
        }
        if(next.empty()){for(auto r:cur[0].key) cerr<<int(r)<<" ";cerr<<"dead end at "<<i<<"\n";return 2;}
        auto lessCost=[](const Node& a,const Node& b){
            if(a.rank!=b.rank) return a.rank<b.rank;
            return a.key<b.key;
        };
        int allowed=width;
        if(next.size()>size_t(width) && x>=30) allowed=width*3/2;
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
