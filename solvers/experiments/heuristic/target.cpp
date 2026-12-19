// Bidirectional open residual search. Input is canonical indices, with some twos reserved.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Key=array<unsigned char,24>;
using LL=long long;
struct Node {Key a; LL cost,rank; int parent,r;};
struct Table {
    static constexpr int M=1<<18;
    int gen[M]={}, idx[M], epoch=0;
    int& locate(Key const& a,vector<Node> const& nodes){
        unsigned h=0;
        for(auto r:a){if(!r)break; h=h*101+r;}
        h=(h*2654435761u)>>14;
        while(gen[h]==epoch && idx[h]>=0 && nodes[idx[h]].a!=a)h=(h+1)%M;
        if(gen[h]!=epoch){gen[h]=epoch;idx[h]=-1;}
        return idx[h];
    }
} hash1,hash2;
vector<int> c,moves;
vector<Key> boundary;
void expand(int i,int dir,int width,const vector<Node>& cur,vector<Node>& next){
    hash1.epoch++;
    int x=c[i], anchor=-1;
    next.clear();
    for(int p=0;p<int(cur.size());p++){
        auto &a=cur[p].a;
        bool exact=false;
        for(auto r:a){if(r==(dir==1?100-x:x))exact=true;if(!r)break;}
        for(int j=0;j<24;j++){
            if(j && a[j]==a[j-1])continue;
            int r=a[j],before=dir==1?r+x:(r?r:100),after=before-x;
            if(before>100 || after<0)continue;
            bool keep=p==0 && before==moves[i];
            if(i>640 && !keep && exact && (dir==1?before!=100:after!=0)) continue;
            auto b=a;
            int q=dir==1?before%100:after;
            b[j]=q;
            int k=j;
            if(q>r)while(k && b[k]>b[k-1]){swap(b[k],b[k-1]);k--;}
            else while(k<23 && b[k]<b[k+1]){swap(b[k],b[k+1]);k++;}
            LL cost=cur[p].cost+(before==100?i+4:0);
            int& id=hash1.locate(b,next);
            if(id<0){id=next.size();next.push_back({b,cost,0,p,before});}
            else if(next[id].cost>cost)next[id]={b,cost,0,p,before};
            if(keep)anchor=id;
        }
    }
    assert(anchor>=0);
    swap(next[0],next[anchor]);
    if(int(next.size())<=width)return;
    int waiting[101]={};
    if(dir==-1){
        for(int t=max(i-24,0);t<i;t++){
            int item=c[t];
            for(int r=100;r>=1;r--)waiting[r]=min(waiting[r]+r,r>=item?waiting[r-item]+r-item:100000);
        }
    }
    for(auto& v:next){
        int slack=0,count=0,repeats=0,last=0,penalty=0;
        for(int r:v.a){
            if(!r)break;
            count++;slack+=r;
            repeats=r==last?repeats+1:0;
            penalty+=repeats*80+waiting[r];
            last=r;
        }
        LL projected=v.cost+(slack/100)*1LL*(dir==1?i+5:-i-3);
        v.rank=projected*100+count*(dir==1?70:95)+penalty;
    }
    nth_element(next.begin()+1,next.begin()+width,next.end(),[](const Node& a,const Node& b){
        return a.rank==b.rank?a.a<b.a:a.rank<b.rank;
    });
    next.resize(width);
}
int main(int argc,char** argv){
    assert(argc==2);
    int width=stoi(argv[1]);
    assert(width>=1 && width<=4096);
    int n;cin>>n;c.resize(n);moves.resize(n);boundary.resize(n+1);
    for(int i=0;i<n;i++)cin>>c[i]>>moves[i];
    vector<int> loss(n+1);
    for(int i=n-1;i>=0;i--){
        auto a=boundary[i+1];
        if(c[i]){
            auto j=find(a.begin(),a.end(),moves[i]%100);
            assert(j!=a.end()); *j=moves[i]-c[i];
            sort(a.rbegin(),a.rend());
        }
        boundary[i]=a;
        int slack=0;for(int r:a)slack+=r;
        loss[i]=loss[i+1]+slack/100;
    }
    int improvements=0,saved=0;
    for(int lo=0;lo<n;lo+=128){
        int hi=min(n,lo+128);
        int peak=0;
        for(int i=lo;i<hi;i++)peak=max(peak,loss[i]-loss[min(i+32,hi)]);
        if(lo>=640 && peak<18)continue;
        int limit=lo<640 || peak>=28?width:width/3;
        limit=max(limit,16);
        vector<int> index;
        for(int i=lo;i<hi;i++)if(c[i])index.push_back(i);
        int m=index.size();
        vector<vector<Node>> up(m+1),down(m+1);
        up[0].push_back({boundary[lo],0,0,0,0});
        down[m].push_back({boundary[hi],0,0,0,0});
        LL orig=0;
        for(int j=0;j<m;j++){
            expand(index[j],1,limit,up[j],up[j+1]);
            expand(index[m-j-1],-1,limit,down[m-j],down[m-j-1]);
            if(moves[index[j]]==100)orig+=index[j]+4;
        }
        LL best=orig;
        int cut=-1,l=0,h=0;
        if(lo==0){
            for(int k=0;k<int(down[0].size());k++)if(down[0][k].cost<best){
                cut=0;h=k;best=down[0][k].cost;
            }
        }
        for(int j=0;j<=m;j++){
            hash2.epoch++;
            auto &u=up[j],&d=down[j];
            for(int k=0;k<int(u.size());k++)hash2.locate(u[k].a,u)=k;
            for(int k=0;k<int(d.size());k++){
                int p=hash2.locate(d[k].a,u);
                if(p>=0 && u[p].cost+d[k].cost<best){
                    cut=j;l=p;h=k;best=u[p].cost+d[k].cost;
                }
            }
        }
        if(cut>=0){
            improvements++;saved+=orig-best;
            for(int j=cut;j>0;j--){auto v=up[j][l];moves[index[j-1]]=v.r;l=v.parent;}
            for(int j=cut;j<m;j++){auto v=down[j][h];moves[index[j]]=v.r;h=v.parent;}
        }
    }
    cerr<<"windows improved "<<improvements<<" saving "<<saved<<'\n';
    for(int x:moves)cout<<x<<' ';
}
