#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Layer=unordered_map<string,int>;
constexpr int inf=100000000;
long long solve(const vector<int>& a,int k,int H){
 vector<Layer> d(H);
 d[0][""]=0;
 int far=inf,s=0,b=0;
 long long base=0;
 for(int i=int(a.size())-1;i>=0;i--){
   int x=a[i],rise=x>s,u=i?1:4;
   s+=100*rise-x;b+=rise;base+=b*u;
   vector<Layer> out(H);
   int f=far+H*u;
   auto push=[&](int e,string z,int cost){
     cost+=e*u;
     if(e==H){f=min(f,cost);return;}
     int S=s+100*e;
     if(int(z.size())>min(S,b+e))z.resize(min(S,b+e));
     for(int j=0;j<int(z.size());j++)z[j]=min(int(z[j]),S/(j+1));
     auto p=out[e].emplace(std::move(z),cost);
     if(!p.second)p.first->second=min(p.first->second,cost);
   };
   if(rise && far<inf)push(H-1,string(s+100*(H-1),100),far);
   for(int e=0;e<H;e++)for(auto& p:d[e]){
     const string& z=p.first;
     string y=z;
     y.insert(lower_bound(y.begin(),y.end(),100-x,greater<int>()),char(100-x));
     push(e+1-rise,std::move(y),p.second);
     if(e<rise)continue;
     for(int j=0;j<int(z.size()) && z[j]>=x;j++){
       if(j && z[j]==z[j-1])continue;
       y=z;y.erase(j,1);
       if(z[j]>x)y.insert(lower_bound(y.begin(),y.end(),z[j]-x,greater<int>()),char(z[j]-x));
       push(e-rise,std::move(y),p.second);
     }
   }
   for(auto& l:out)if(int(l.size())>k){
     vector<int> costs;
     for(auto& p:l)costs.push_back(p.second);
     nth_element(costs.begin(),costs.begin()+k-1,costs.end());
     int cut=costs[k-1];
     string z;
     for(auto it=l.begin();it!=l.end();){
       if(it->second<cut){++it;continue;}
       auto& y=it->first;
       z.resize(max(z.size(),y.size()));
       for(size_t j=0;j<y.size();j++)z[j]=max(z[j],y[j]);
       it=l.erase(it);
     }
     l.emplace(z,cut);
   }
   d.swap(out);far=min(f,inf);
 }
 for(auto& l:d)for(auto& p:l)far=min(far,p.second);
 return base+far;
}
int main(){
 int n,k,h;
 while(cin>>n>>k>>h){
   vector<int>a(n);for(auto& x:a){cin>>x;assert(x>0&&x<100);}
   auto t=clock();auto v=solve(a,k,h);
   cout<<v<<" "<<double(clock()-t)/CLOCKS_PER_SEC<<endl;
 }
}
