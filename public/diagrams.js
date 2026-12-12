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
// Spec 017: EBS volume types, and a second diagram for s3, ddb, iam and ec2 (MORE).
DG.ebs=()=>{const r=[["gp3","SSD · 3,000 IOPS baseline at any size","80,000","64 TiB"],["gp2","SSD · 3 IOPS per GiB, burst","16,000","16 TiB"],["io2 Block Express","SSD · critical DBs · Multi-Attach","256,000","64 TiB"],["io1","SSD · Provisioned IOPS · Multi-Attach","64,000","16 TiB"],["st1","HDD · sequential throughput","500","16 TiB"],["sc1","HDD · cold data, lowest cost","250","16 TiB"]];
 let b=X(30,20,"Volume type","s","start")+X(210,20,"Use","s","start")+X(470,20,"Max IOPS","s","start")+X(560,20,"Max size","s","start");
 r.forEach((v,i)=>{const y=30+i*37;b+=R(20,y,175,30,i===0||i===2?"h":"b")+X(32,y+20,v[0],i===0||i===2?"w":"t","start")+X(210,y+20,v[1],"s","start")+X(470,y+20,v[2],"","start")+X(560,y+20,v[3],"","start")});
 b+=X(20,264,"Multi-Attach: io1/io2 only · up to 16 Nitro instances · same AZ as the volume","s","start")+X(20,284,"HDD volumes (st1, sc1) cannot be boot volumes · an EBS volume lives in one AZ","s","start");
 return SV(640,296,b,"EBS volume types")};
const MORE={
s3:()=>{let b=X(20,22,"S3 Intelligent-Tiering: automatic moves after consecutive days without access","t","start");
 [["Frequent Access","new objects","h"],["Infrequent Access","after 30 days","b"],["Archive Instant","after 90 days","b"],["Archive tiers","opt-in · restore","o"]].forEach(([t,s,c],i)=>{const x=20+i*155;b+=Bx(x,40,140,60,t,s,c);if(i)b+=A(x-15,70,x,70)});
 b+=A(245,100,245,132,"")+A(400,100,400,132,"")+P("M555 100 V132 H90 V102")+X(320,152,"A read moves the object back to Frequent Access (archive tiers: restore first)","s");
 b+=X(320,180,"Automatic tiers: milliseconds, no retrieval fees · small monitoring fee per object","s")+X(320,200,"Objects under 128 KB are not monitored and always stay in Frequent Access","s");
 return SV(640,214,b,"S3 Intelligent-Tiering access tiers")},
ddb:()=>{let b=X(20,22,"Table · composite primary key","t","start");
 [["PlayerId","partition key"],["GameTitle","sort key"],["TopScore",""],["Wins",""]].forEach(([c,s],i)=>{const x=20+i*150;b+=R(x,34,140,40,i<2?"h":"b")+X(x+70,s?51:59,c,i<2?"w":"t")+(s?X(x+70,67,s,"w"):"")});
 [["p-101","Galaxy Run","8,450","12"],["p-207","Galaxy Run","9,120","30"]].forEach((r,j)=>r.forEach((v,i)=>{const x=20+i*150,y=80+j*34;b+=R(x,y,140,28)+X(x+70,y+19,v)}));
 b+=A(170,148,170,180)+X(182,168,"to query one game across all players","s","start");
 b+=X(20,202,"Global secondary index (can be added any time)","t","start");
 [["GameTitle","partition key"],["TopScore","sort key ↓"],["PlayerId","projected"]].forEach(([c,s],i)=>{const x=20+i*150;b+=R(x,212,140,40,i<2?"h":"b")+X(x+70,229,c,i<2?"w":"t")+X(x+70,245,s,i<2?"w":"s")});
 b+=X(480,229,"Query, descending,","s","start")+X(480,245,"Limit 10 = leaderboard","s","start");
 return SV(640,266,b,"DynamoDB composite primary key and a global secondary index")},
iam:()=>{let b=X(320,22,"Effective permissions = identity-based policy ∩ permissions boundary","t")+`<circle cx="240" cy="152" r="115" class="o"/><circle cx="400" cy="152" r="115" class="o"/>`;
 b+=X(190,122,"Identity policy","t")+X(190,142,"s3:* · ec2:*","s")+X(190,184,"ec2 → denied","s");
 b+=X(450,122,"Boundary","t")+X(450,142,"s3:* · cloudwatch:*","s")+X(450,184,"cloudwatch → denied","s");
 b+=X(320,148,"s3:*","t")+X(320,166,"allowed","s")+X(320,288,"A boundary never grants permissions on its own · an explicit deny always wins","s");
 return SV(640,298,b,"Permissions boundary intersection")},
ec2:()=>{let b="";[["Cluster","one AZ · lowest latency","HPC, tightly coupled"],["Spread","1 instance per rack · max 7/AZ","few critical instances"],["Partition","partitions on separate racks","Kafka, Cassandra, HDFS"]].forEach(([t,s,u],i)=>{const x=20+i*205;b+=R(x,10,190,140,"o")+X(x+95,32,t,"t");
  if(i===0)for(let k=0;k<6;k++)b+=R(x+35+(k%3)*42,50+Math.floor(k/3)*44,36,36,"h");
  if(i===1)for(let k=0;k<3;k++)b+=R(x+15+k*58,48,50,88)+R(x+25+k*58,76,30,30,"h");
  if(i===2)for(let k=0;k<3;k++){b+=R(x+15+k*58,48,50,88);for(let m=0;m<3;m++)b+=R(x+22+k*58,55+m*26,36,20,"h")}
  b+=X(x+95,172,s,"s")+X(x+95,190,u,"t")});
 return SV(640,200,b,"EC2 placement groups")}
};
// Spec 025 (research R5): diagrams for the topics that had none, inspired by the Mermaid diagrams of the
// open SAA-C03 repository (MIT, see credits.txt) and redrawn with facts checked on the AWS documentation.
const SRC=(y)=>X(620,y,"Inspired by the open SAA-C03 repository (MIT)","s","end");
DG.files=()=>{let b=X(20,20,"Which file service?","t","start");
 [["Amazon EFS","NFS · Linux · Multi-AZ · grows and shrinks"],["FSx for Windows File Server","SMB · Active Directory · Windows"],["FSx for Lustre","HPC · sub-ms · linked to an S3 bucket"],["FSx for NetApp ONTAP","NFS + SMB + iSCSI · snapshots, clones"]].forEach(([t,u],i)=>{const y=32+i*44;b+=R(20,y,250,36,i?"b":"h")+X(32,y+23,t,i?"t":"w","start")+X(282,y+23,u,"s","start")});
 b+=R(20,214,600,74,"o")+X(32,234,"From the data center","t","start")+Bx(32,244,150,34,"On-premises NAS")+A(182,261,250,261)+Bx(252,244,150,34,"AWS DataSync","copy, verify, schedule","h")+A(402,261,460,261)+Bx(462,244,150,34,"EFS · FSx · S3");
 b+=X(20,312,"S3 File Gateway: on-premises NFS/SMB share whose files are stored as objects in Amazon S3","s","start")+SRC(334);
 return SV(640,342,b,"AWS file services and data migration")};
DG.mon=()=>{let b=Bx(20,118,140,44,"AWS resources","EC2, RDS, Lambda…","h");
 [["CloudWatch","metrics · logs · alarms",20],["CloudTrail","API calls: who, what, when",86],["AWS Config","configuration history · rules",152],["VPC Flow Logs","IP traffic of ENIs",218]].forEach(([t,u,y])=>{b+=A(160,140,238,y+22)+Bx(240,y,170,44,t,u)});
 b+=Bx(470,20,150,44,"Alarm → SNS","notify people")+Bx(470,86,150,44,"EventBridge","rules → automation")+Bx(470,152,150,44,"Auto Scaling","scale on a metric")+Bx(470,218,150,44,"S3 · Athena","long-term analysis");
 b+=A(410,42,468,42)+A(410,56,468,108)+A(410,62,468,174)+A(410,240,468,240)+A(410,108,468,230);
 b+=X(20,290,"X-Ray: traces of single requests across services · AWS Health: AWS events on your resources","s","start")+SRC(312);
 return SV(640,320,b,"Monitoring and auditing services")};
DG.iac=()=>{let b=Bx(20,30,140,48,"Template","YAML / JSON","h")+A(160,54,208,54)+Bx(210,30,140,48,"Stack","one unit of resources")+A(350,54,398,54)+Bx(400,30,220,48,"Resources","EC2, VPC, RDS, S3…");
 b+=Bx(210,108,140,48,"Change set","preview before update")+A(280,108,280,80)+Bx(400,108,220,48,"Drift detection","resources changed by hand?")+A(510,108,510,80);
 b+=R(20,186,600,74,"o")+X(32,206,"StackSets","t","start")+X(32,226,"one template → stacks in many accounts and Regions","s","start")+X(32,246,"automatic deployment to new accounts of an OU","s","start");
 b+=X(20,284,"DeletionPolicy: Retain or Snapshot keeps data when the stack or resource is deleted","s","start")+SRC(306);
 return SV(640,314,b,"AWS CloudFormation: template, stack, change set, drift, StackSets")};
DG.cont=()=>{let b=Bx(20,110,120,48,"Amazon ECR","image registry","h")+A(140,134,198,96)+A(140,134,198,172);
 b+=Bx(200,70,150,48,"Amazon ECS","AWS orchestrator")+Bx(200,148,150,48,"Amazon EKS","Kubernetes");
 b+=A(350,94,408,94)+A(350,172,408,94)+A(350,94,408,172)+A(350,172,408,172);
 b+=Bx(410,70,210,48,"AWS Fargate","serverless · no instances","h")+Bx(410,148,210,48,"EC2 capacity","you manage the instances");
 b+=Bx(200,12,150,40,"Load balancer","ALB in front of a service")+A(275,52,275,70);
 b+=X(20,232,"Task role (ECS) or pod identity (EKS): AWS permissions per task or pod, not per host","s","start")+X(20,254,"ECS Anywhere / EKS Anywhere: the same orchestrators on your own servers","s","start")+SRC(276);
 return SV(640,284,b,"Containers on AWS: registry, orchestrator and capacity")};
DG.cost=()=>{let b=X(20,20,"See · control · optimize · buy","t","start");
 [["Cost Explorer","analyze, forecast",20,"h"],["AWS Budgets","alerts and actions",227,"b"],["Cost allocation tags","chargeback by tag",434,"b"]].forEach(([t,u,x,c])=>{b+=Bx(x,34,186,50,t,u,c)});
 b+=Bx(20,104,280,50,"CUR 2.0 (AWS Data Exports)","line items in S3 → Athena")+Bx(320,104,300,50,"Cost Anomaly Detection","unusual spend, no fixed threshold");
 b+=Bx(20,174,280,50,"AWS Compute Optimizer","rightsizing from real utilization")+Bx(320,174,300,50,"Trusted Advisor · Cost Optimization Hub","idle resources, savings in one place");
 b+=R(20,244,600,50,"o")+X(32,264,"Buy: Savings Plans / RIs for the 24/7 baseline · Spot for interruptible work","t","start")+X(32,284,"On-Demand for short or unpredictable peaks","s","start")+SRC(314);
 return SV(640,322,b,"Cost management tools and purchase options")};
MORE.ebs=()=>{let b=R(20,12,290,150,"o")+X(32,32,"AZ a","t","start")+Bx(40,44,110,40,"EC2","","h")+A(150,64,190,64)+Bx(192,44,100,40,"EBS volume")+Bx(40,110,250,40,"Instance store: lost on stop","");
 b+=A(242,84,242,186)+Bx(150,188,184,44,"Snapshot in S3","incremental · Regional","h");
 b+=A(334,210,398,78)+A(334,210,398,210)+R(400,12,220,120,"o")+X(412,32,"AZ b / other Region","t","start")+Bx(420,52,180,40,"New volume from snapshot")+Bx(400,190,220,44,"Copy snapshot","to another Region · re-encrypt");
 b+=X(20,262,"Move a volume to another AZ through a snapshot · AWS Backup or DLM automate snapshots","s","start")+SRC(282);
 return SV(640,290,b,"EBS volume, snapshot and copy to another AZ or Region")};
export const diag=t=>DG[t]?`<div class="dg">${DG[t]()}${MORE[t]?MORE[t]():""}</div>`:"";
