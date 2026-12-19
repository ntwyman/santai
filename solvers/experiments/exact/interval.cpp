// Fixed-boundary interval DP for W=100, positive sizes.
#include <algorithm>
#include <array>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using State=string; // ascending positive residual bytes
struct Node { int cost, prev, action; };
int debt(int r){return (r*3)%5;}
State step(const State &s,int r,int x) {
    State a=s;
    if(r!=100)a.erase(a.find(char(r)),1);
    if(r>x)a.insert(lower_bound(a.begin(),a.end(),char(r-x)),r-x);
    return a;
}
int main(){
 int n,windows,budget;
 if(!(cin>>n>>windows>>budget)||n<1||windows<1||budget<1)return 1;
 vector<int> c(n),move(n),slack(n+1),loss(n+1),twos(n+1);
 vector<State> orig(n+1);
 for(auto &x:c)if(!(cin>>x)||x<=0||x>100)return 1;
 for(int i=0;i<n;i++){
    int &r=move[i];
    if(!(cin>>r)||r<c[i]||r>100)return 1;
    orig[i+1]=step(orig[i],r,c[i]);
    slack[i+1]=slack[i]+100*(r==100)-c[i];
    loss[i+1]=loss[i]+slack[i+1]/100;
    twos[i+1]=twos[i]+(c[i]==2);
 }
 int last=0;
 while(windows--){
    int l,h;
    if(!(cin>>l>>h)||l<last||l>=h||h>n)return 1;
    last=h;
    int cap=loss[h]-loss[l]-1;
    int d=0;
    bool mod=true;
    for(int i=l;i<h;i++)if(c[i]!=2&&c[i]%5)mod=false;
    for(int r:orig[h]){
       d+=debt(r);
       if(r==1||r==3)mod=false;
    }
    vector<Node> trace{{0,-1,0}};
    unordered_map<State,int> layer,next;
    layer[orig[l]]=0;
    bool abort=false;
    for(int i=l;i<h && !layer.empty()&&!abort;i++){
       int x=c[i],rem=twos[h]-twos[i+1]+d;
       next.clear();
       // For each slot, smallest leftover after using any subset of next j items.
       array<array<int,101>,9> waste{};
       int look=min(8,h-i-1);
       for(int r=0;r<=100;r++)waste[0][r]=r;
       for(int j=1;j<=look;j++){
           int y=c[i+j];
           for(int r=0;r<=100;r++)
             waste[j][r]=r<y?waste[j-1][r]:min(waste[j-1][r],waste[j-1][r-y]);
       }
       for(const auto &[state,id]:layer){
          int sum=0,need=0;
          for(int r:state){sum+=r;need+=debt(r);}
          bool force=orig[h].size()<=1&&state.find(char(x))!=string::npos;
          for(int j=0;j<=int(state.size());j++){
             int r=j==int(state.size())?100:state[j];
             if(r<x||(j&&r==state[j-1])||(force&&r!=x))continue;
             int a=r-x,s=sum+100*(r==100)-x;
             int cost=trace[id].cost+s/100;
             if(cost>cap|| (mod&&(a==1||a==3||need-debt(r)+debt(a)>rem)))continue;
             State after=step(state,r,x);
             if(i+1==h&&after!=orig[h])continue;
             auto found=next.find(after);
             if(found!=next.end()&&trace[found->second].cost<=cost)continue;
             int bound=cost;
             for(int k=1;k<=look&&bound<=cap;k++){
                int z=0;
                for(int v:after)z+=waste[k][v];
                bound+=(z+99-slack[i+1+k]%100)/100;
             }
             if(bound>cap)continue;
             if(found==next.end()){
                next.emplace(after,int(trace.size()));
                trace.push_back({cost,id,r});
                if(int(trace.size())>budget){abort=true;break;}
             }else trace[found->second]={cost,id,r};
          }
          if(abort)break;
       }
       layer.swap(next);
    }
    int gain=0;
    if(!abort&&!layer.empty()){
       int id=layer.at(orig[h]);
       gain=cap+1-trace[id].cost;
       for(int i=h-1;i>=l;i--){
          move[i]=trace[id].action;
          id=trace[id].prev;
       }
    }
    cout<<l<<' '<<h<<' '<<int(abort)<<' '<<trace.size()<<' '<<gain<<'\n';
 }
 for(int r:move)cout<<r<<' ';
 cout<<'\n';
}
