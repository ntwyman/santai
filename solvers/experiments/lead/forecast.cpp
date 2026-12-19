// Restricted reverse DP for positive sizes, W=100, L=3.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <unordered_map>
using namespace std;
using Key = array<unsigned char,20>;
struct Hash {
    size_t operator()(Key k) const {
        unsigned h=0;
        for(auto r:k) h=101*h+r;
        return h;
    }
};
struct Step {unsigned short parent; unsigned char slot;};
struct Node {Key key; long long gap; Step step; long long rank;};
int main(int argc,char **argv){
    if(argc!=4) return 1;
    int width=stoi(argv[1]), mods=stoi(argv[2]);
    if(width<1 || width>21845) return 1;
    int pressure=stoi(argv[3]);
    vector<int> c;
    for(int x;cin>>x;) c.push_back(x);
    // Best reachable sum <= r after t future items, separately for each slot.
    constexpr int horizon=24;
    vector<int> slackAt(c.size());
    for(int i=int(c.size())-1, slack=0;i>=0;--i)
        slackAt[i]=slack=(slack+100-c[i])%100;
    vector<Node> cur(1), next;
    vector<Step> trace;
    vector<size_t> offset(c.size());
    unordered_map<Key,int,Hash> pos;
    for(int i=int(c.size())-1;i>=0;--i){
        int x=c[i];
        int waste[101][horizon]={};
        bool reachable[101]={true};
        int depth=min(i,horizon);
        for(int t=0;t<depth;t++){
            int size=c[i-1-t];
            for(int r=100;r>=size;r--) reachable[r]|=reachable[r-size];
            for(int r=1;r<=100;r++) waste[r][t]=reachable[r]?0:1+waste[r-1][t];
        }
        next.clear(); pos.clear();
        for(int p=0;p<int(cur.size());p++){
            Key a=cur[p].key;
            for(int j=0;j<20;j++){
                if(j && a[j]==a[j-1]) continue;
                if(a[j] && a[j]<x) continue;
                Key b=a;
                b[j]=(a[j]?a[j]:100)-x;
                sort(b.begin(),b.end());
                int slack=0, irregular=0;
                for(int r:b){slack+=r; irregular+=r%5!=0;}
                if(irregular>mods || slack>999 || (i>20 && (find(b.begin(),b.end(),1)!=b.end() || find(b.begin(),b.end(),3)!=b.end()))) continue;
                long long gap=cur[p].gap+(slack/100)*(i?1:4);
                auto [it,fresh]=pos.emplace(b,next.size());
                int lower[horizon]={};
                long long rank=8*gap;
                int twos=0, slots=0;
                for(int r:b) if(r){
                    slots++;
                    twos+=(3*r)%5;
                    for(int t=0;t<depth;t++) lower[t]+=waste[r][t];
                }
                for(int t=0;t<depth;t++){
                    int d=lower[t]-slackAt[i-1-t];
                    if(d>0) rank+=8*((d+99)/100);
                }
                rank+=pressure*slots+24*(twos/5);
                Node v={b,gap,{(unsigned short)p,(unsigned char)j},rank};
                if(fresh) next.push_back(v);
                else if(next[it->second].gap>gap) next[it->second]=v;
            }
        }
        if(next.empty()){for(auto r:cur[0].key) cerr<<int(r)<<" ";cerr<<"dead end at "<<i<<"\n";return 2;}
        auto lessCost=[](const Node& a,const Node& b){
            if(a.rank!=b.rank) return a.rank<b.rank;
            return a.key<b.key;
        };
        // Keep additional near-ties around the nominal beam cutoff.
        if(int(next.size())>width){
            nth_element(next.begin(),next.begin()+width,next.end(),lessCost);
            long long cutoff=next[width].rank;
            auto tail=partition(next.begin()+width,next.end(),[&](const Node& a){
                return a.rank<=cutoff+2;
            });
            int keep=min(3*width,int(tail-next.begin()));
            if(keep<tail-next.begin()) nth_element(next.begin()+width,next.begin()+keep,tail,lessCost);
            next.resize(keep);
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
