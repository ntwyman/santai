// Ascending scan removes each item from a reverse packing. Keep reference path.
#include <algorithm>
#include <array>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Key=array<unsigned char,24>;
struct Hash {
    size_t operator()(const Key& a) const {
        size_t h=0;
        for(int x:a){ if(!x) break; h=h*101+x; }
        return h;
    }
};
struct Edge { unsigned short parent; unsigned char residual; };
struct Node { Key key; long long cost,rank; Edge edge; };
int main(int argc,char**argv){
    if(argc!=3)return 1;
    int width=stoi(argv[1]), penalty=stoi(argv[2]);
    int n,m;
    if(!(cin>>n>>m)||width<2||width>60000||m>=24)return 1;
    vector<Node> cur(1),next;
    for(int j=0,r;j<m;j++){cin>>r;cur[0].key[j]=r;}
    vector<Edge> trace;
    trace.reserve(size_t(n)*width);
    vector<size_t> offset(n);
    unordered_map<Key,int,Hash> pos;
    for(int i=0;i<n;i++){
        int x,ref;
        cin>>x>>ref;
        pos.clear();next.clear();
        Key target{};
        bool found=false;
        for(int p=0;p<int(cur.size());p++){
            auto a=cur[p].key;
            for(int j=0;j<24;j++){
                if(j && a[j]==a[j-1])continue;
                int r=a[j],q=r+x;
                if(q>100) continue;
                bool anchor=p==0 && q==ref;
                if(!anchor && (q==99||q==97))continue;
                Key b=a;
                b[j]=q%100;
                int k=j;
                if(q==100){
                    while(k<23 && b[k+1]){swap(b[k],b[k+1]);k++;}
                }else{
                    while(k && b[k]>b[k-1]){swap(b[k],b[k-1]);k--;}
                }
                if(anchor){target=b;found=true;}
                long long cost=cur[p].cost+(q==100?i+4:0);
                auto [it,fresh]=pos.try_emplace(b,next.size());
                if(fresh || cost<next[it->second].cost){
                    Node node{b,cost,0,{(unsigned short)p,(unsigned char)r}};
                    if(fresh) next.push_back(node);
                    else next[it->second]=node;
                }
                if(!r)break;
            }
        }
        if(!found)return 2;
        swap(next[0],next[pos.at(target)]);
        if(int(next.size())>width){
            for(auto &v:next){
                int slack=0,twos=0,slots=0;
                for(int r:v.key){
                    if(!r)break;
                    slack+=r; slots++; twos+=(2*r)%5;
                }
                // Add back the cost of later openings at the earliest possible index.
                v.rank=10*(v.cost+1LL*(slack/100)*(i+5))+penalty*slots+60*(twos/5);
            }
            nth_element(next.begin()+1,next.begin()+width,next.end(),[](const Node &a,const Node &b){
                return a.rank!=b.rank?a.rank<b.rank:a.key<b.key;
            });
            next.resize(width);
        }
        offset[i]=trace.size();
        for(auto &v:next)trace.push_back(v.edge);
        cur.swap(next);
    }
    if(cur[0].key[0])return 3;
    cout<<cur[0].cost<<'\n';
    int p=0;
    for(int i=n-1;i>=0;i--){
        auto e=trace[offset[i]+p];
        cout<<int(e.residual)<<' ';
        p=e.parent;
    }
}
