// Whole-window search. Positive sizes in fifths, zeros only for reserved deliveries.
#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
using namespace std;
using Key=array<unsigned char,24>;
struct Node {Key a; int cost,rank,prev;};
int main(int argc,char** argv){
    if(argc!=3)return 1;
    int cap=stoi(argv[1]),up=stoi(argv[2]);
    if(cap<1 || cap>32768)return 1;
    int n;cin>>n;
    vector<int> c(n);
    for(int &x:c)cin>>x;
    if(!up)reverse(c.begin(),c.end());
    vector<unsigned> reachable(n+1,1);
    for(int i=n-1;i>=0;i--)reachable[i]=(reachable[i+1]|(reachable[i+1]<<c[i]))&((1<<20)-1);
    vector<Node> cur(1),nxt;
    vector<vector<int>> history;
    int N=1;while(N<cap*64)N*=2;
    vector<int> loc(N),gen(N,-1);
    for(int i=0;i<n;i++){
        int x=c[i];
        nxt.clear();
        int wait[21]={};
        for(int t=min(n,i+49)-1;t>i;--t)
            for(int r=19;r>0;r--){
                int hold=up?20-r:r;
                wait[r]=min(wait[r]+hold,r>=c[t]?wait[r-c[t]]+(r==c[t]?0:hold+(up?1:-1)*c[t]):1000000);
            }
        for(int p=0;p<int(cur.size());p++){
            auto &before=cur[p].a;
            int sum=0;
            for(int r:before){if(!r)break;sum+=up?20-r:r;}
            for(int j=0;j<24;j++){
                if(j && (!x||before[j-1]==before[j]))continue;
                int r=before[j]?before[j]:20;
                if(r<x)continue;
                int s=r-x;
                if(x && !(reachable[i+1]>>s&1))continue;
                Key a=before;
                if(x){
                    a[j]=s;
                    int z=j;
                    if(r==20)while(z&&a[z]>a[z-1]){swap(a[z],a[z-1]);z--;}
                    else while(z<23&&a[z]<a[z+1]){swap(a[z],a[z+1]);z++;}
                }
                int cost=cur[p].cost+(up?sum:sum+20*(r==20&&x)-x)/20;
                unsigned h=1;for(int y:a){if(!y)break;h=37*h+y;}
                int id=(h*2654435761u ^ (h>>12))&(N-1);
                while(gen[id]==i && nxt[loc[id]].a!=a)id=(id+1)&(N-1);
                if(gen[id]==i && nxt[loc[id]].cost<=cost)continue;
                if(gen[id]!=i){gen[id]=i;loc[id]=int(nxt.size());nxt.emplace_back();}
                int rank=20*cost, last=0, copies=0;
                for(int y:a){
                    if(!y)break;
                    copies=y==last?copies+1:0;
                    rank+=wait[y]+10+10*copies;last=y;
                }
                nxt[loc[id]]={a,cost,rank,(p<<5)+int(x?r:0)};
            }
        }
        if(nxt.empty()){cout<<"FAIL\n";return 0;}
        if(int(nxt.size())>cap){
            nth_element(nxt.begin(),nxt.begin()+cap,nxt.end(),[](const Node &a,const Node &b){
                return a.rank==b.rank?a.a<b.a:a.rank<b.rank;});
            nxt.resize(cap);
        }
        history.emplace_back();
        for(auto &v:nxt)history.back().push_back(v.prev);
        cur.swap(nxt);
    }
    auto finish=find_if(cur.begin(),cur.end(),[](const Node &v){return !v.a[0];});
    if(finish==cur.end()){cout<<"FAIL\n";return 0;}
    int winner=finish-cur.begin();
    vector<int> actions(n);
    for(int i=n-1,p=winner;i>=0;--i){
        int v=history[i][p];
        actions[up?i:n-1-i]=v&31;
        p=v>>5;
    }
    cout<<cur[winner].cost;
    for(int r:actions)cout<<" "<<r;
    cout<<'\n';
}
