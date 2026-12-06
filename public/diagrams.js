// Architecture diagrams of the review atlas, drawn as inline SVG (docs/specs/015-split-code.md).
// Styled by the .dg rules in styles.css; labels in English like the questions.
const R=(x,y,w,h,c="b")=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" class="${c}"/>`;
const X=(x,y,s,c="",a="middle")=>`<text x="${x}" y="${y}" class="${c}" text-anchor="${a}">${s}</text>`;
const A=(x1,y1,x2,y2,c="ar")=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${c}"/>`;
const P=(d,c="ar")=>`<path d="${d}" class="${c}"/>`;
const SV=(w,h,body,label)=>`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${label}"><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z"/></marker></defs>${body}</svg>`;
const Bx=(x,y,w,h,t,s,c="b")=>R(x,y,w,h,c)+X(x+w/2,y+(s?h/2-2:h/2+5),t,c==="h"?"w":"t")+(s?X(x+w/2,y+h/2+15,s,c==="h"?"w":"s"):"");
const DG={
vpc:()=>{let b=R(10,10,620,280,"o")+X(24,32,"Region · VPC 10.0.0.0/16","t","start")+Bx(270,40,100,30,"Internet GW","","h");
 for(const o of[0,300]){b+=R(30+o,82,280,198,"o")+X(44+o,102,o?"AZ b":"AZ a","t","start")+R(45+o,112,250,66)+X(170+o,131,"Public subnet","t")+Bx(115+o,143,110,26,"NAT gateway","","h")+R(45+o,192,250,74)+X(175+o,214,"Private subnet","t","start")+X(175+o,246,"0.0.0.0/0 → NAT","s","start")+Bx(60+o,226,90,28,"EC2","","h")+A(105+o,226,150+o,170)+A(170+o,143,o?350:290,72)}
 return SV(640,300,b,"VPC across two AZs with one NAT gateway per AZ")},
sgnacl:()=>SV(640,270,R(20,24,600,210,"o")+X(36,48,"Subnet · Network ACL: stateless · allow + deny · rules in number order","t","start")+[60,340].map(o=>R(o,68,240,140)+X(o+120,92,"Security group","t")+X(o+120,112,"stateful · allow only · ENI level","s")+Bx(o+70,135,100,44,"EC2","","h")).join("")+X(320,258,"Return traffic: the SG allows it automatically, the NACL needs ephemeral ports 1024-65535","s"),"Security groups inside a subnet protected by a network ACL"),
conn:()=>{let b="";const hub=[170,150];const sp=[[30,40,"VPC A"],[215,40,"VPC B"],[30,232,"VPC C"],[215,232,"VPN"],[10,135,"DX gateway"]];
 for(const[x,y,t]of sp){const w=t==="DX gateway"?90:90;b+=A(x+w/2,y+15,hub[0],hub[1],"")+Bx(x,y,w,30,t)}
 b+=`<circle cx="170" cy="150" r="40" class="h"/>`+X(170,146,"Transit","w")+X(170,162,"Gateway","w")+X(170,288,"Transitive hub · route tables for isolation","s");
 b+=X(490,30,"Peering: one-to-one, not transitive","t")+Bx(350,48,80,30,"A")+Bx(450,48,80,30,"B")+Bx(550,48,70,30,"C")+A(430,63,450,63,"")+A(530,63,550,63,"")+X(490,100,"A cannot reach C through B","s");
 b+=R(350,125,270,62)+X(485,148,"Gateway endpoint","t")+X(485,170,"S3, DynamoDB · route table target · free","s")+R(350,200,270,62)+X(485,223,"Interface endpoint (PrivateLink)","t")+X(485,245,"ENI with private IP · paid · reachable via DX/VPN","s");
 return SV(640,300,b,"Transit Gateway, peering and VPC endpoints")},
iam:()=>{const st=["Explicit deny in any applicable policy?","Does the organization SCP allow the action?","Does an identity- or resource-based policy allow it?","Do the permissions boundary and session policy allow it?"];let b="";
 st.forEach((s,i)=>{const y=12+i*58;b+=R(20,y,420,38)+X(230,y+24,s,"t")+A(440,y+19,498,y+19)+Bx(500,y+2,120,34,"DENY","","r")+X(470,y+13,i?"no":"yes","s")+A(230,y+38,230,y+58)+X(240,y+52,i?"yes":"no","s","start")});
 b+=Bx(170,244,120,36,"ALLOW","","g")+X(470,266,"Default: implicit deny","s");
 return SV(640,292,b,"IAM policy evaluation logic")},
wa:()=>{let b=`<polygon points="20,72 320,14 620,72" class="h"/>`+X(320,60,"AWS Well-Architected Framework","w");
 [["Operational","Excellence"],["Security",""],["Reliability",""],["Performance","Efficiency"],["Cost","Optimization"],["Sustain-","ability"]].forEach((p,i)=>{const x=30+i*100;b+=R(x,82,90,118)+X(x+45,p[1]?136:144,p[0],"t")+(p[1]?X(x+45,154,p[1],"t"):"")});
 b+=R(20,208,600,26)+X(320,226,"Well-Architected Tool · lenses · periodic risk reviews","s");return SV(640,244,b,"The six pillars of the Well-Architected Framework")},
ec2:()=>{const r=[["On-Demand","no commitment, per second",0,"0%"],["Savings Plans","1-3 years · Compute = most flexible",.72,"up to 72%"],["Reserved Instances","Standard or Convertible",.72,"up to 72%"],["Spot","2-minute interruption notice",.9,"up to 90%"]];let b=X(400,20,"Discount vs On-Demand","s");
 r.forEach((v,i)=>{const y=34+i*56;b+=X(20,y+14,v[0],"t","start")+X(20,y+32,v[1],"s","start")+R(250,y,Math.max(4,300*v[2]),24,"h")+X(258+Math.max(4,300*v[2]),y+17,v[3],"t","start")});return SV(640,260,b,"EC2 purchasing options and discounts")},
s3:()=>{const r=[["S3 Standard","milliseconds","—"],["Intelligent-Tiering","milliseconds (auto tiers)","—"],["Standard-IA","milliseconds","30 days"],["One Zone-IA","milliseconds · 1 AZ","30 days"],["Glacier Instant Retrieval","milliseconds","90 days"],["Glacier Flexible Retrieval","minutes – hours","90 days"],["Glacier Deep Archive","12 – 48 hours","180 days"]];
 let b=X(30,20,"Storage class (storage cost ↓ going down)","s","start")+X(340,20,"Retrieval","s","start")+X(530,20,"Min. duration","s","start");
 r.forEach((v,i)=>{const y=30+i*37;b+=R(20,y,290,30,i<2?"h":"b")+X(34,y+20,v[0],i<2?"w":"t","start")+X(340,y+20,v[1],"","start")+X(530,y+20,v[2],"","start")});return SV(640,292,b,"S3 storage classes")},
db:()=>{let b="";[["AZ a",20],["AZ b",225],["Other Region",440]].forEach(([t,x])=>{b+=R(x,20,185,180,"o")+X(x+12,42,t,"t","start")});
 b+=Bx(42,96,140,44,"Primary","","h")+Bx(247,58,140,44,"Standby","no reads")+Bx(247,136,140,44,"Read replica","reads")+Bx(462,96,140,44,"Read replica","promote for DR");
 b+=A(182,108,247,82)+A(182,124,247,156,"ar ds")+A(182,118,462,118,"ar ds");
 b+=X(320,226,"Solid line → Standby: synchronous replication, automatic failover, same endpoint","s")+X(320,248,"Dashed → Read replica: asynchronous, scales reads, must be promoted (new endpoint)","s");return SV(640,260,b,"RDS Multi-AZ and read replicas")},
ddb:()=>{let b="";[["Lazy loading (cache-aside)",20,"miss: the app reads the DB and writes to cache · stale data possible → TTL"],["Write-through",146,"every write updates DB and cache · fresh data, slower writes"]].forEach(([t,y,s])=>{b+=X(20,y,t,"t","start")+Bx(20,y+14,100,36,"App","","h")+Bx(250,y+14,120,36,"Cache")+Bx(500,y+14,120,36,"Database")+A(120,y+32,250,y+32)+P(`M70 ${y+50} V${y+68} H560 V${y+52}`)+X(320,y+88,s,"s")});return SV(640,250,b,"Caching strategies: lazy loading and write-through")},
elb:()=>{let b=Bx(260,8,120,30,"Users","","h")+A(320,38,320,58)+Bx(60,58,520,36,"Application Load Balancer · nodes in every AZ · health checks");
 [[60,"AZ a"],[330,"AZ b"]].forEach(([x,t])=>{b+=R(x,112,250,130,"o")+X(x+14,134,t,"t","start")});
 [130,240,400,510].forEach(cx=>{b+=A(cx,94,cx,160)+Bx(cx-45,160,90,36,"EC2")});
 b+=Bx(60,256,520,28,"Auto Scaling group · min 2 · desired 4 · max 8 · target tracking","","h");return SV(640,292,b,"ALB and Auto Scaling group across two AZs")},
msg:()=>{let b=Bx(20,110,110,40,"Producer","","h")+A(130,130,180,130)+Bx(180,110,110,40,"SNS topic");
 [["SQS thumbnail","Lambda",30],["SQS metadata","ECS task",110],["SQS moderation","EC2 worker",190]].forEach(([q,c,y])=>{b+=A(290,130,350,y+20)+Bx(350,y,130,40,q)+A(480,y+20,515,y+20)+Bx(515,y,105,40,c)});
 b+=X(320,256,"Fan-out: each queue gets a copy · independent retries · DLQ after maxReceiveCount","s");return SV(640,266,b,"SNS fan-out to multiple SQS queues")},
edge:()=>{let b=X(20,18,"Failover (active-passive)","t","start")+Bx(20,48,110,36,"Route 53","","h")+Bx(190,28,160,36,"Primary · ALB")+Bx(190,94,160,36,"Secondary · S3")+A(130,60,190,46)+A(130,72,190,112,"ar ds")+X(270,82,"health check","s");
 b+=X(400,18,"Weighted (canary)","t","start")+Bx(400,48,100,36,"Route 53","","h")+Bx(530,28,90,36,"Blue 90%")+Bx(530,94,90,36,"Green 10%")+A(500,60,530,46)+A(500,72,530,112);
 b+=X(20,168,"CloudFront","t","start")+Bx(20,182,100,36,"Users","","h")+A(120,200,180,200)+Bx(180,182,170,36,"Edge location (cache)")+A(350,200,400,200)+Bx(400,182,220,36,"Origin: S3 (OAC) o ALB")+X(320,248,"Cache hit at the edge · miss → origin · origin group for failover","s");return SV(640,260,b,"Route 53 routing and CloudFront")},
sec:()=>{let b=Bx(20,30,150,40,"KMS key","","h")+X(95,90,"GenerateDataKey","s")+A(170,50,250,50)+Bx(250,22,170,56,"Data key","plaintext + encrypted")+A(335,78,335,128)+Bx(250,128,170,40,"Encrypt the file locally")+A(420,148,460,148)+R(460,110,160,80)+X(540,138,"Encrypted file","t")+X(540,158,"+ encrypted data key","s")+X(540,176,"stored together","s");
 b+=X(320,226,"KMS Encrypt handles up to 4 KB · larger payloads use envelope encryption","s");return SV(640,240,b,"Envelope encryption with KMS")},
dr:()=>{let b=X(320,24,"DR strategies: from cheapest to fastest","t");[["Backup & restore","RPO/RTO: hours","backups only"],["Pilot light","tens of minutes","data live, compute off"],["Warm standby","minutes","scaled-down copy on"],["Active/active","near zero","2 Regions serving"]].forEach((v,i)=>{const x=20+i*155;b+=R(x,44,140,84,i===3?"h":"b")+X(x+70,70,v[0],i===3?"w":"t")+X(x+70,92,v[1],i===3?"w":"s")+X(x+70,112,v[2],i===3?"w":"s")});
 b+=A(20,152,620,152)+X(20,174,"Lower cost and complexity","s","start")+X(620,174,"Lower RPO/RTO","s","end");return SV(640,190,b,"Disaster recovery strategies")},
infra:()=>{let b=R(20,20,420,220,"o")+X(36,44,"Region (≥ 3 AZs, low-latency private network)","t","start");
 ["AZ a","AZ b","AZ c"].forEach((t,i)=>{const x=40+i*133;b+=R(x,60,120,160)+X(x+60,84,t,"t")+R(x+15,100,90,40,"h")+X(x+60,125,"data center","w")+R(x+15,155,90,40,"h")+X(x+60,180,"data center","w")});
 [["Edge location","CloudFront, Route 53",40],["Local Zone","near large cities",110],["Outposts","in your data center",180]].forEach(([t,s,y])=>{b+=Bx(465,y,155,52,t,s)});return SV(640,256,b,"Regions, Availability Zones and edge")},
data:()=>{let b="";const r1=[["Sources","IoT, app, log",20],["Kinesis / Firehose","streaming",235],["S3 data lake","Parquet + partitions",450]],r2=[["QuickSight","dashboard",20],["Athena · Redshift · EMR","query and analysis",235],["Glue","ETL + Data Catalog",450]];
 r1.forEach(([t,s,x])=>{b+=Bx(x,30,170,56,t,s)});r2.forEach(([t,s,x])=>{b+=Bx(x,140,170,56,t,s)});
 b+=A(190,58,235,58)+A(405,58,450,58)+A(535,86,535,140)+A(450,168,405,168)+A(235,168,190,168);return SV(640,220,b,"Analytics pipeline on AWS")}
};
export const diag=t=>DG[t]?`<div class="dg">${DG[t]()}</div>`:"";
