// W=100,L=3, positive items. Output extra minutes over suffix bound.
#include <algorithm>
#include <array>
#include <bitset>
#include <iostream>
#include <vector>
#include <unordered_map>
#include <cstdint>
#include <cassert>
using namespace std;
using K=array<unsigned char,8>;
using V=unsigned char __attribute__((vector_size(16)));
using Cost=int64_t;
const Cost INF=1LL<<55;
struct Node {K a; Cost cost, rank; int delay, penalty;};
int main(int argc,char**argv){
    assert(argc==2);
    int width=stoi(argv[1]); assert(width>0);
    vector<int> c;
    for(int x;cin>>x;){assert(0<x && x<=100);c.push_back(x);}
    reverse(c.begin(),c.end());
    int n=c.size();
    vector<int> slack(n+17);
    for(int t=0;t<n;t++) slack[t+1]=(slack[t]+100-c[t])%100;
    // relaxed starts at time t covering any level at least e
    vector<array<Cost,3>> jump(n+1,{INF,INF,INF});
    jump[0][0]=0;
    vector<Node> cur,next;
    unordered_map<uint64_t,int> pos;
    Cost far=INF,answer=INF;
    for(int t=0;t<=n;t++){
        int h=min(16,n-t);
        V waste[200]={},threshold={};
        bitset<200> reach;reach[0]=true;
        for(int j=0;j<h;j++){
            reach|=reach<<c[t+j];
            threshold[j]=slack[t+j+1];
            int best=0;
            for(int r=1;r<200;r++){
                if(reach[r])best=r;
                waste[r][j]=r-best;
            }
        }
        for(int e=0;e<2;e++)if(jump[t][e]<INF){
            K key={}; key[0]=slack[t]+100*e;
            cur.push_back({key,jump[t][e]});
            jump[t][e+1]=min(jump[t][e+1],jump[t][e]);
        }
        far=min(far,jump[t][2]);
        if(t==n){
            answer=far;
            for(auto &v:cur)answer=min(answer,v.cost);
            break;
        }
        for(auto &v:cur){
            V w={};
            for(int r:v.a)if(r)w+=waste[r];
            int loss=0,priority=-100;
            for(int j=0;j<h;j++){
                int step=(int(w[j])+99-int(threshold[j]))/100;
                loss+=step*(t+j+1==n?4:1);
                int p=loss*7-j;
                if(p>priority){
                    priority=p; v.penalty=loss; v.delay=j+1;
                }
            }
            v.rank=v.cost*7+priority;
        }
        auto cmp=[](const Node &a,const Node &b){
            return a.rank!=b.rank?a.rank<b.rank:a.a<b.a;
        };
        auto discard=[&](const Node &v){
            Cost &dst=jump[t+v.delay][0];
            dst=min(dst,v.cost+v.penalty);
        };
        if(int(cur.size())>width){
            nth_element(cur.begin(),cur.begin()+width,cur.end(),cmp);
            for(size_t k=width;k<cur.size();k++)discard(cur[k]);
            cur.resize(width);
        }
        int x=c[t],unit=t+1==n?4:1;
        pos.clear();next.clear();
        Cost nextFar=far+2*unit;
        if(x>slack[t])jump[t+1][1]=min(jump[t+1][1],far+unit);
        for(auto &v:cur){
            int sum=0;for(int r:v.a)sum+=r;
            for(int j=-1;j<8;j++){
                if(j>=0 && (v.a[j]<x || (j && v.a[j]==v.a[j-1])))continue;
                int e=(sum-x+(j<0?100:0))/100;
                Cost cost=v.cost+e*unit;
                if(e>=2){nextFar=min(nextFar,cost);continue;}
                if(j<0 && v.a[7]){discard(v);continue;}
                K b=v.a;
                b[j<0?7:j]=(j<0?100:b[j])-x;
                sort(b.begin(),b.end(),greater<unsigned char>());
                uint64_t id; __builtin_memcpy(&id,b.data(),8);
                auto [it,fresh]=pos.emplace(id,next.size());
                if(fresh)next.push_back({b,cost});
                else next[it->second].cost=min(next[it->second].cost,cost);
            }
        }
        cur.swap(next);far=nextFar;
    }
    cout<<answer<<'\n';
}
